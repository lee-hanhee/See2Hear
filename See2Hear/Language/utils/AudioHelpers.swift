import AVFoundation
import Foundation
import Speech
import UIKit

func requestSpeechPermissions() async throws {
    let speechStatus = await withCheckedContinuation { continuation in
        SFSpeechRecognizer.requestAuthorization { status in
            continuation.resume(returning: status)
        }
    }
    try Task.checkCancellation()
    let micGranted = await AVAudioApplication.requestRecordPermission()
    guard speechStatus == .authorized, micGranted else {
        throw SpeechError.notAuthorized
    }
}

/// Keep the last usable transcript across repeated partial results and empty final results.
struct UtteranceTranscript {
    private(set) var text = ""

    mutating func update(_ result: String) -> Bool {
        let result = result.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !result.isEmpty, result != text else { return false }
        text = result
        return true
    }
}

final class ListenSession: @unchecked Sendable {
    private let recognizer: SFSpeechRecognizer
    private let audioEngine = AVAudioEngine()
    private let request = SFSpeechAudioBufferRecognitionRequest()
    private let lock = NSLock()

    private var recognitionTask: SFSpeechRecognitionTask?
    private var silenceTimerTask: Task<Void, Never>?
    private var maxDurationTask: Task<Void, Never>?
    private var continuation: CheckedContinuation<String, Error>?
    private var transcript = UtteranceTranscript()
    private var isCompleted = false

    private let listeningHaptics: Bool
    /// Receives each partial and final transcript on the recognizer's callback queue.
    private let onTranscript: @Sendable (String) -> Void

    init(recognizer: SFSpeechRecognizer, listeningHaptics: Bool,
         onTranscript: @escaping @Sendable (String) -> Void = { _ in }) {
        self.listeningHaptics = listeningHaptics
        self.onTranscript = onTranscript
        self.recognizer = recognizer
        self.request.shouldReportPartialResults = true
        self.request.requiresOnDeviceRecognition = true
    }

    func run() async throws -> String {
        try Task.checkCancellation()
        let audioSession = AVAudioSession.sharedInstance()
        try audioSession.setCategory(.playAndRecord, mode: .measurement, options: [.duckOthers, .defaultToSpeaker])
        try audioSession.setActive(true, options: .notifyOthersOnDeactivation)

        let inputNode = audioEngine.inputNode
        let format = inputNode.outputFormat(forBus: 0)
        guard format.channelCount > 0, format.sampleRate > 0 else {
            try? audioSession.setActive(false, options: .notifyOthersOnDeactivation)
            throw SpeechError.recognizerUnavailable
        }
        inputNode.installTap(onBus: 0, bufferSize: 1024, format: format) { [request] buffer, _ in
            request.append(buffer)
        }

        // The task that installs the tap owns teardown, even if cancellation arrives
        // before the recognition continuation has been installed.
        defer {
            maxDurationTask?.cancel()
            audioEngine.stop()
            inputNode.removeTap(onBus: 0)
            request.endAudio()
            recognitionTask?.cancel()
            recognitionTask = nil
            try? audioSession.setActive(false, options: .notifyOthersOnDeactivation)
        }
        try Task.checkCancellation()
        audioEngine.prepare()
        try audioEngine.start()

        if listeningHaptics {
            await MainActor.run {
                guard !Task.isCancelled else { return }
                UIImpactFeedbackGenerator(style: .medium).impactOccurred()
            }
        }

        return try await withCheckedThrowingContinuation { (cont: CheckedContinuation<String, Error>) in
            lock.lock()
            if isCompleted {
                lock.unlock()
                cont.resume(throwing: CancellationError())
                return
            }
            self.continuation = cont
            lock.unlock()

            scheduleSilenceTimer(seconds: 5.0)
            maxDurationTask = Task { [weak self] in
                try? await Task.sleep(for: .seconds(10.0))
                guard !Task.isCancelled else { return }
                self?.finish()
            }

            recognitionTask = recognizer.recognitionTask(with: request) { [weak self] result, error in
                guard let self else { return }

                if let result {
                    let text = result.bestTranscription.formattedString
                    self.lock.lock()
                    guard !self.isCompleted else {
                        self.lock.unlock()
                        return
                    }
                    let changed = self.transcript.update(text)
                    self.lock.unlock()
                    if changed { self.onTranscript(text) }

                    if result.isFinal {
                        self.finish()
                        return
                    }
                    if changed { self.scheduleSilenceTimer(seconds: silenceDelay(for: text)) }
                }

                if let error {
                    self.lock.lock()
                    let hasTranscript = !self.transcript.text.isEmpty
                    self.lock.unlock()
                    self.complete(with: hasTranscript ? nil : error)
                }
            }
        }
    }

    func finish() {
        complete(with: nil)
    }

    func cancel() {
        complete(with: CancellationError())
    }

    private func scheduleSilenceTimer(seconds: TimeInterval) {
        lock.lock()
        defer { lock.unlock() }
        guard !isCompleted else { return }
        silenceTimerTask?.cancel()
        silenceTimerTask = Task { [weak self] in
            try? await Task.sleep(for: .seconds(seconds))
            guard !Task.isCancelled else { return }
            self?.finish()
        }
    }

    private func complete(with error: Error?) {
        lock.lock()
        guard !isCompleted else {
            lock.unlock()
            return
        }
        isCompleted = true
        let transcript = transcript.text
        let cont = continuation
        continuation = nil
        silenceTimerTask?.cancel()
        lock.unlock()

        if error == nil && listeningHaptics {
            Task { @MainActor in
                UINotificationFeedbackGenerator().notificationOccurred(.success)
            }
        }

        if let error {
            cont?.resume(throwing: error)
        } else {
            cont?.resume(returning: transcript)
        }
    }
}

final class SpeakSession: NSObject, AVSpeechSynthesizerDelegate, @unchecked Sendable {
    private let synthesizer = AVSpeechSynthesizer()
    private let lock = NSLock()
    private var continuation: CheckedContinuation<Void, Error>?
    private var isCompleted = false

    override init() {
        super.init()
        synthesizer.delegate = self
    }

    @MainActor
    func speak(_ text: String, locale: Locale) async throws {
        try Task.checkCancellation()
        let audioSession = AVAudioSession.sharedInstance()
        try audioSession.setCategory(.playback, mode: .voicePrompt, options: [.duckOthers])
        try audioSession.setActive(true, options: .notifyOthersOnDeactivation)

        defer { try? audioSession.setActive(false, options: .notifyOthersOnDeactivation) }

        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = preferredVoice(for: locale)

        try await withCheckedThrowingContinuation { (cont: CheckedContinuation<Void, Error>) in
            lock.lock()
            if isCompleted {
                lock.unlock()
                cont.resume(throwing: CancellationError())
                return
            }
            self.continuation = cont
            lock.unlock()
            synthesizer.speak(utterance)
        }
    }

    @MainActor
    func cancel() {
        synthesizer.stopSpeaking(at: .immediate)
        complete(with: CancellationError())
    }

    func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        complete(with: nil)
    }

    func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didCancel utterance: AVSpeechUtterance) {
        complete(with: CancellationError())
    }

    private func complete(with error: Error?) {
        lock.lock()
        guard !isCompleted else {
            lock.unlock()
            return
        }
        isCompleted = true
        let cont = continuation
        continuation = nil
        lock.unlock()

        if let error {
            cont?.resume(throwing: error)
        } else {
            cont?.resume()
        }
    }
}

/// Name of the voice the app speaks with when the phone has it installed.
private let preferredVoiceName = "Allison"

/// Picks Allison, preferring her Enhanced or Premium download, and otherwise the highest-quality installed voice
/// for the locale. `AVSpeechSynthesisVoice(language:)` alone returns the basic compact voice, and on iOS 26 it
/// ignores the voice chosen in Settings.
private func preferredVoice(for locale: Locale) -> AVSpeechSynthesisVoice? {
    let language = locale.identifier.replacingOccurrences(of: "_", with: "-")
    let candidates = AVSpeechSynthesisVoice.speechVoices().filter {
        $0.language == language && !$0.voiceTraits.contains(.isNoveltyVoice)
    }
    func rank(_ voice: AVSpeechSynthesisVoice) -> Int {
        (voice.name == preferredVoiceName ? 10 : 0) + voice.quality.rawValue
    }
    return candidates.max { rank($0) < rank($1) } ?? AVSpeechSynthesisVoice(language: language)
}
