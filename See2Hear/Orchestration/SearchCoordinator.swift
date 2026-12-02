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
    private var sessionTask: Task<Void, Never>?
    private var roundTask: Task<Void, Error>?

    init(camera: any FrameCapturing, speech: any SpeechInterfacing, vision: any VisionModelInvoking,
         haptics: any HapticControlling, pulseDuration: Duration = .seconds(2),
         searchReminderInterval: Duration = .seconds(10)) {
        self.camera = camera
        self.speech = speech
        self.vision = vision
        self.haptics = haptics
        self.pulseDuration = pulseDuration
        self.searchReminderInterval = searchReminderInterval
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

    private func runSession() async throws {
        try await camera.start()
        try await speech.greet()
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

    func cancelRound() {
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
        camera.setPaused(false)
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
        try await announce(.searchStarted, for: query)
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

    /// Searches until two consecutive detector outputs contain a sign, then pauses a recorded source.
    private func findSign(for query: SignQuery, rejected: inout RejectedSigns) async throws -> [Sighting] {
        var streak = SightingStreak()
        var nextReminder = ContinuousClock.now.advanced(by: searchReminderInterval)
        detectionTimes = []
        detectionRate = nil
        camera.setPaused(false)
        defer { camera.discardFrames() }
        for try await sample in camera.frames() {
            try Task.checkCancellation()
            let boxes = try await vision.detect(frame: sample.frame, category: query.label)
            try Task.checkCancellation()
            recordDetection()
            let box = rejected.eligible(boxes, at: sample.timestamp).first
            scanPreview = ScanPreview(detections: boxes, target: box)
            if let sightings = streak.observe(box, in: sample) {
                camera.setPaused(true)
                return sightings
            }
            haptics.apply(HapticFeedback(strength: box.map { .guiding(closeness: $0.centeringCloseness) } ?? .off))
            if ContinuousClock.now >= nextReminder {
                let announcedAt = ContinuousClock.now
                try await announce(.stillSearching, for: query)
                try Task.checkCancellation()
                phase = .searching
                streak = SightingStreak()
                detectionTimes = []
                detectionRate = nil
                // Keep a ten-second cadence while skipping intervals occupied by long playback.
                nextReminder = announcedAt.advanced(by: searchReminderInterval)
                if nextReminder <= .now {
                    nextReminder = .now.advanced(by: searchReminderInterval)
                }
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
