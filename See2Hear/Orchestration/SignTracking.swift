import Foundation

struct CapturedFrame {
    let frame: CameraFrame
    let timestamp: TimeInterval
}

struct TrackedSign {
    let box: SignBoundingBox
    let timestamp: TimeInterval

    func overlap(with next: SignBoundingBox, at time: TimeInterval) -> Double {
        guard time > timestamp, time - timestamp <= 0.5 else { return 0 }
        return overlap(with: next)
    }

    func overlap(with next: SignBoundingBox) -> Double {
        guard box.frameWidth == next.frameWidth, box.frameHeight == next.frameHeight else { return 0 }
        let intersection = box.rect.intersection(next.rect)
        let area = intersection.width * intersection.height
        let union = box.rect.width * box.rect.height + next.rect.width * next.rect.height - area
        return area / union
    }

    func matching(_ candidates: [SignBoundingBox], at time: TimeInterval,
                  afterPlayback: Bool = false) -> TrackedSign? {
        var best: SignBoundingBox?
        var bestOverlap = 0.0
        for candidate in candidates {
            let score = afterPlayback ? overlap(with: candidate) : overlap(with: candidate, at: time)
            if score >= 0.40 && score > bestOverlap {
                best = candidate
                bestOverlap = score
            }
        }
        return best.map { TrackedSign(box: $0, timestamp: time) }
    }
}

struct RejectedSigns {
    var tracks: [TrackedSign] = []

    mutating func eligible(_ candidates: [SignBoundingBox], at time: TimeInterval) -> [SignBoundingBox] {
        tracks = tracks.compactMap { $0.matching(candidates, at: time, afterPlayback: true) }
        return candidates.filter { candidate in
            !tracks.contains { $0.overlap(with: candidate) >= 0.40 }
        }
    }
}

private extension SignBoundingBox {
    var rect: CGRect { CGRect(x: x, y: y, width: width, height: height) }
}

extension SignBoundingBox {
    /// The box center as a fraction of the frame size on each axis (0...1, from the top left).
    var centerFraction: (x: Double, y: Double) {
        ((Double(x) + Double(width) / 2) / Double(frameWidth), (Double(y) + Double(height) / 2) / Double(frameHeight))
    }

    /// Where a box center must stay for the sign to be read, as fractions of the frame: horizontally
    /// centered (within 15% of the frame width of the middle) and between 20% and 80% of the frame height.
    static let readyZone = (x: 0.35...0.65, y: 0.2...0.8)

    /// Beep mode: the box center must be close to the middle of the frame horizontally.
    static let beepZone = (x: 0.45...0.55, y: 0.2...0.8)

    var nearCenter: Bool { isCentered(in: Self.readyZone) }

    func isCentered(in zone: (x: ClosedRange<Double>, y: ClosedRange<Double>)) -> Bool {
        zone.x.contains(centerFraction.x) && zone.y.contains(centerFraction.y)
    }

    /// Fraction of the frame size that gives full guiding strength on each axis.
    fileprivate static let centeredTolerance = 0.12

    /// Distance of the box center from the frame center on each axis, as a fraction of the frame size (0...0.5).
    fileprivate var centeringOffset: (x: Double, y: Double) {
        (abs((Double(x) + Double(width) / 2) / Double(frameWidth) - 0.5),
         abs((Double(y) + Double(height) / 2) / Double(frameHeight) - 0.5))
    }

    /// 1 inside the centered zone, falling linearly to 0 at a frame corner.
    /// Both axes count, so moving toward center along either one strengthens the feedback.
    var centeringCloseness: Double {
        let excessX = max(0, centeringOffset.x - Self.centeredTolerance)
        let excessY = max(0, centeringOffset.y - Self.centeredTolerance)
        let maxExcess = (0.5 - Self.centeredTolerance) * 2.0.squareRoot()
        return 1 - (excessX * excessX + excessY * excessY).squareRoot() / maxExcess
    }
}

/// A detector box together with the frame it was found in, kept so the frame can be read later.
struct Sighting {
    let frame: CameraFrame
    let track: TrackedSign
}

/// Confirms a candidate once the same sign (overlapping boxes) has stayed horizontally centered for `duration`
/// seconds of frame time. A miss or off-center frame is ignored unless it lasts longer than the 0.5 s tracking
/// window; a different sign starts the streak over.
struct SightingStreak {
    let duration: TimeInterval
    private var startedAt: TimeInterval?
    /// The two most recent sightings, which the slow track reads.
    private var recent: [Sighting] = []

    init(duration: TimeInterval) {
        self.duration = duration
    }

    /// Returns the two latest sightings, oldest first, once the sign has been held long enough.
    mutating func observe(_ box: SignBoundingBox?, in sample: CapturedFrame) -> [Sighting]? {
        let time = sample.timestamp
        guard let box, box.nearCenter else {
            if let last = recent.last, time - last.track.timestamp > 0.5 { reset() }
            return nil
        }
        if let last = recent.last, last.track.overlap(with: box, at: time) < 0.40 { reset() }
        let start = startedAt ?? time
        startedAt = start
        recent = Array((recent + [Sighting(frame: sample.frame, track: TrackedSign(box: box, timestamp: time))]).suffix(2))
        return recent.count == 2 && time - start >= duration ? recent : nil
    }

    private mutating func reset() {
        startedAt = nil
        recent = []
    }
}

/// Votes over the reads of one sighting streak. A value wins only with more than half of all reads,
/// so an abstaining read counts against it; with two reads, both must agree.
struct SignBatch {
    struct Observation {
        let reading: SignReading?
        let distance: SignDistanceBand
    }
    enum Outcome {
        case speak(SpeechFeedback)
        case unreadableGate
        case wrongGate(Int)
        /// A direction row for other gates: skipped without an announcement.
        case otherGates
    }
    var observations: [Observation] = []

    private func majority<T: Equatable>(_ values: [T]) -> T? {
        values.first { value in values.filter { $0 == value }.count * 2 > observations.count }
    }

    func outcome(for query: SignQuery) -> Outcome {
        let voters: [Observation]
        var arrow: ArrowDirection?
        switch query.label {
        case .gate:
            let reading = majority(observations.compactMap(\.reading))
            switch reading {
            case .gate(let number):
                guard number == query.requestedGateID else { return .wrongGate(number) }
            case .gateDirection(let gates, let direction):
                guard let requested = query.requestedGateID, gates.contains(requested) else { return .otherGates }
                arrow = direction
            case .arrow, nil:
                return .unreadableGate
            }
            voters = observations.filter { $0.reading == reading }
        case .restaurant, .washroom:
            voters = observations
            if case .arrow(let direction) = majority(observations.compactMap(\.reading)) { arrow = direction }
        }
        let event = SearchFeedbackEvent.recognized(arrowDirection: arrow, distanceToSign: majority(voters.map(\.distance)))
        return .speak(SpeechFeedback(query: query, event: event))
    }
}
