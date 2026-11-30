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

/// Confirms a candidate once consecutive detector outputs each contain a box, wherever the boxes are.
struct SightingStreak {
    static let length = 2
    private var sightings: [Sighting] = []

    /// Returns the streak's sightings, oldest first, once it is long enough.
    mutating func observe(_ box: SignBoundingBox?, in sample: CapturedFrame) -> [Sighting]? {
        guard let box else {
            sightings = []
            return nil
        }
        sightings.append(Sighting(frame: sample.frame, track: TrackedSign(box: box, timestamp: sample.timestamp)))
        return sightings.count >= Self.length ? Array(sightings.suffix(Self.length)) : nil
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
            guard case .gate(let number) = majority(observations.compactMap(\.reading)) else {
                return .unreadableGate
            }
            guard number == query.requestedGateID else {
                return .wrongGate(number)
            }
            voters = observations.filter { $0.reading == .gate(number) }
        case .restaurant, .washroom:
            voters = observations
            if case .arrow(let direction) = majority(observations.compactMap(\.reading)) { arrow = direction }
        }
        let event = SearchFeedbackEvent.recognized(arrowDirection: arrow, distanceToSign: majority(voters.map(\.distance)))
        return .speak(SpeechFeedback(query: query, event: event))
    }
}
