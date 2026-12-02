import CoreGraphics
import Foundation
import Observation
import os

@MainActor
@Observable
final class SearchCoordinator {
    enum Phase: Equatable {
        case stopped, starting, listening, searching, reading, speaking, stopping
        case suspended(String)
    }

    private(set) var phase: Phase = .stopped
    private(set) var isEnabled = false
    var isLoadingModel: Bool { speech.isLoadingModel }
    var heardText: String { speech.heardText }
    var listeningStatus: String { speech.isLoadingModel ? "Loading model…" : speech.activity.status }

    /// Debug aid: what the detector found in the latest processed frame.
    struct ScanPreview {
        /// The frame the detector ran on, so the boxes can be drawn exactly where they were found.
        let image: CGImage
        let detections: [SignBoundingBox]
        /// The candidate being centered or read, if any.
        let target: SignBoundingBox?
    }
    private(set) var scanPreview: ScanPreview?
    /// Debug aid: detector calls per second over the most recent calls of the current search or read.
    private(set) var detectionRate: Double?
    private var detectionTimes: [ContinuousClock.Instant] = []
    private var suspensionReason: String?
    /// Recovery requested while the previous session was still cleaning up.
    private var resumeAfterCleanup = false
    private let camera: any FrameCapturing
    private let speech: any SpeechInterfacing
    private let vision: any VisionModelInvoking
    private let haptics: any HapticControlling
    private let logger = Logger(subsystem: "See2Hear", category: "Orchestration")
    private let pulseDuration: Duration
    private let searchReminderInterval: Duration
    /// How long (in frame time) a sign must stay roughly centered before it is read.
    private let confirmationDuration: TimeInterval
    private let behavior: Behavior

    /// `report` reads a held sign and speaks the result. `beep` never reads or speaks after confirming the
    /// request: it buzzes briefly and repeatedly while the target's center is in `SignBoundingBox.beepZone`.
    enum Behavior { case report, beep }

    /// Where the target's center has to be for this coordinator to act on it.
    var targetZone: (x: ClosedRange<Double>, y: ClosedRange<Double>) {
        switch behavior {
        case .report: SignBoundingBox.readyZone
        case .beep: SignBoundingBox.beepZone
        }
    }
    private var sessionTask: Task<Void, Never>?
    private var roundTask: Task<Void, Error>?
    private var greetingTask: Task<Void, Never>?

    init(camera: any FrameCapturing, speech: any SpeechInterfacing, vision: any VisionModelInvoking,
         haptics: any HapticControlling, pulseDuration: Duration = .seconds(2),
         searchReminderInterval: Duration = .seconds(10), confirmationDuration: TimeInterval = 1,
         behavior: Behavior = .report) {
        self.camera = camera
        self.speech = speech
        self.vision = vision
        self.haptics = haptics
        self.pulseDuration = pulseDuration
        self.searchReminderInterval = searchReminderInterval
        self.confirmationDuration = confirmationDuration
        self.behavior = behavior
    }

    func start() {
        switch phase {
        case .stopped, .suspended: break
        case .starting, .listening, .searching, .reading, .speaking, .stopping: return
        }
        isEnabled = true
        suspensionReason = nil
        phase = .starting
        sessionTask = Task {
            defer {
                camera.stop()
                resetOutputs()
                roundTask = nil
                sessionTask = nil
                phase = suspensionReason.map(Phase.suspended) ?? .stopped
                if resumeAfterCleanup {
                    resumeAfterCleanup = false
                    resumeIfEnabled()
                }
            }
            do {
                try await runSession()
            } catch {
                if !Task.isCancelled { stop(reason: error.localizedDescription) }
            }
        }
    }

    /// Restarts an enabled session. During cleanup, the restart waits until cleanup finishes.
    func resumeIfEnabled() {
        guard isEnabled else { return }
        if phase == .stopping {
            resumeAfterCleanup = true
        } else {
            start()
        }
    }

    /// The greeting plays while the first round already listens, so people can answer right away.
    private func runSession() async throws {
        try await camera.start()
        greetingTask = Task { try? await self.speech.greet() }
        defer { stopGreeting() }
        while !Task.isCancelled {
            phase = .listening
            let round = Task { try await self.runRound() }
            roundTask = round
            do {
                try await round.value
            } catch is CancellationError {
                // Cancelling one round returns to listening while the session remains enabled.
            } catch {
                guard !Task.isCancelled, !round.isCancelled else { continue }
                if phase == .listening || Self.resourceUnavailable(error) { throw error }
                logger.error("Search round ended: \(error.localizedDescription, privacy: .public)")
            }
            roundTask = nil
            resetOutputs()
        }
    }

    private static func resourceUnavailable(_ error: Error) -> Bool {
        if let capture = error as? CaptureError {
            switch capture {
            case .permission, .unavailable: return true
            case .frame: return false
            }
        }
        if let model = error as? VisionModelError {
            switch model {
            case .missingModel, .unexpectedOutput: return true
            case .invalidBox, .invalidImage: return false
            }
        }
        return false
    }

    private func stopGreeting() {
        greetingTask?.cancel()
        greetingTask = nil
    }

    func cancelRound() {
        stopGreeting()
        roundTask?.cancel()
        resetOutputs()
    }

    func stop(reason: String? = nil) {
        if reason == nil { isEnabled = false }
        resumeAfterCleanup = false
        suspensionReason = reason
        phase = .stopping
        sessionTask?.cancel()
        cancelRound()
        camera.stop()
        if sessionTask == nil { phase = reason.map(Phase.suspended) ?? .stopped }
    }

    private func resetOutputs() {
        camera.discardFrames()
        haptics.apply(HapticFeedback(strength: .off))
        scanPreview = nil
        detectionRate = nil
        detectionTimes = []
    }

    /// Measures only within one search or read loop, so speech and pulse pauses don't drag the rate down.
    private func recordDetection() {
        let now = ContinuousClock.now
        detectionTimes.append(now)
        if detectionTimes.count > 10 { detectionTimes.removeFirst() }
        guard let first = detectionTimes.first, detectionTimes.count > 1 else { return }
        detectionRate = Double(detectionTimes.count - 1) / ((now - first) / .seconds(1))
    }

    private func runRound() async throws {
        try Task.checkCancellation()
        guard let query = try await speech.listenForQuery() else { return }
        try Task.checkCancellation()
        if let greeting = greetingTask {
            stopGreeting()
            await greeting.value
        }
        try await announce(.searchStarted, for: query)
        switch behavior {
        case .beep:
            try await beepWhenCentered(for: query)
            return
        case .report:
            break
        }
        var rejected = RejectedSigns()
        var attempt = 1
        while true {
            try Task.checkCancellation()
            phase = .searching
            let sightings = try await findSign(for: query, rejected: &rejected)
            phase = .reading
            let batch = try await readWithPulse(sightings, for: query)
            try Task.checkCancellation()
            switch batch.outcome(for: query) {
            case .wrongGate(let number):
                if let last = sightings.last { rejected.tracks.append(last.track) }
                attempt = 1
                try await announce(.wrongGate(observedGateID: number), for: query)
            case .otherGates:
                if let last = sightings.last { rejected.tracks.append(last.track) }
                attempt = 1
            case .unreadableGate:
                if attempt == 3 {
                    try await announce(.recognitionFailed, for: query)
                    return
                }
                try await announce(.retryingRecognition(retryNumber: attempt == 1 ? .first : .second), for: query)
                attempt += 1
            case .speak(let feedback):
                try await announce(feedback.event, for: query)
                return
            }
        }
    }

    private func announce(_ event: SearchFeedbackEvent, for query: SignQuery) async throws {
        try Task.checkCancellation()
        phase = .speaking
        haptics.apply(HapticFeedback(strength: .off))
        try await speech.speak(SpeechFeedback(query: query, event: event))
    }

    /// Beep mode: no guiding vibration, reading, reminders or speech. While the target's center is in the beep
    /// zone (and, for a gate, the screen reads as the requested number) a short strong buzz repeats.
    /// Runs until the round is cancelled.
    private func beepWhenCentered(for query: SignQuery) async throws {
        let beepLength = Duration.milliseconds(200)
        let beepInterval = Duration.milliseconds(500)
        var nextBeep = ContinuousClock.now
        var beepStarted: ContinuousClock.Instant?
        phase = .searching
        detectionTimes = []
        detectionRate = nil
        defer {
            camera.discardFrames()
            haptics.apply(HapticFeedback(strength: .off))
        }
        for try await sample in camera.frames() {
            try Task.checkCancellation()
            let boxes = try await vision.detect(frame: sample.frame, category: query.label)
            try Task.checkCancellation()
            recordDetection()
            let box = boxes.first
            scanPreview = ScanPreview(image: sample.frame.image, detections: boxes, target: box)
            var centered = box?.isCentered(in: SignBoundingBox.beepZone) == true
            if centered, let box, let requested = query.requestedGateID {
                let reading = try await vision.readSign(frame: sample.frame, category: query.label, box: box)
                try Task.checkCancellation()
                centered = reading?.shows(gate: requested) == true
            }
            let now = ContinuousClock.now
            if let started = beepStarted, now - started >= beepLength {
                haptics.apply(HapticFeedback(strength: .off))
                beepStarted = nil
            }
            if centered, now >= nextBeep {
                haptics.apply(HapticFeedback(strength: .high))
                beepStarted = now
                nextBeep = now + beepInterval
            }
        }
        try Task.checkCancellation()
        throw CaptureError.unavailable
    }

    /// Searches until the same sign has stayed roughly centered for `confirmationDuration`.
    /// Reminders play in the background while detection continues; one still playing is cut off when a sign is found.
    private func findSign(for query: SignQuery, rejected: inout RejectedSigns) async throws -> [Sighting] {
        var streak = SightingStreak(duration: confirmationDuration)
        var nextReminder = ContinuousClock.now.advanced(by: searchReminderInterval)
        var reminder: Task<Void, Never>?
        detectionTimes = []
        detectionRate = nil
        defer {
            reminder?.cancel()
            camera.discardFrames()
        }
        for try await sample in camera.frames() {
            try Task.checkCancellation()
            let boxes = try await vision.detect(frame: sample.frame, category: query.label)
            try Task.checkCancellation()
            recordDetection()
            let box = rejected.eligible(boxes, at: sample.timestamp).first
            scanPreview = ScanPreview(image: sample.frame.image, detections: boxes, target: box)
            if let sightings = streak.observe(box, in: sample) {
                if let reminder {
                    reminder.cancel()
                    await reminder.value
                }
                return sightings
            }
            haptics.apply(HapticFeedback(strength: box.map { .guiding(closeness: $0.centeringCloseness) } ?? .off))
            let now = ContinuousClock.now
            if now >= nextReminder {
                nextReminder = now.advanced(by: searchReminderInterval)
                // A reminder still playing is superseded by the next one.
                reminder?.cancel()
                let feedback = SpeechFeedback(query: query, event: .stillSearching)
                reminder = Task { try? await self.speech.speak(feedback) }
            }
        }
        try Task.checkCancellation()
        throw CaptureError.unavailable
    }

    /// Reads the sighting frames themselves, so no new frames are captured while the pulse plays.
    private func readWithPulse(_ sightings: [Sighting], for query: SignQuery) async throws -> SignBatch {
        haptics.apply(HapticFeedback(strength: .high))
        let deadline = ContinuousClock.now.advanced(by: pulseDuration)
        async let pulse: Void = finishPulse(at: deadline)
        var batch = SignBatch()
        for sighting in sightings {
            let box = sighting.track.box
            let reading = try await vision.readSign(frame: sighting.frame, category: query.label, box: box)
            try Task.checkCancellation()
            let distance = try await vision.estimateDistance(frame: sighting.frame, category: query.label, box: box)
            try Task.checkCancellation()
            batch.observations.append(.init(reading: reading, distance: distance))
        }
        try await pulse
        return batch
    }

    private func finishPulse(at deadline: ContinuousClock.Instant) async throws {
        defer { haptics.apply(HapticFeedback(strength: .off)) }
        try await ContinuousClock().sleep(until: deadline)
    }
}
