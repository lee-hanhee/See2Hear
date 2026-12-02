import CoreGraphics
import Foundation
import Observation

/// Boxes-only mode: runs the detectors for the enabled targets on every test-video or camera frame it can,
/// publishing each processed frame with its boxes. It never listens, speaks, or vibrates.
@MainActor
@Observable
final class BoxPreviewSession {
    enum Target: Hashable, CaseIterable {
        case gate(Int)
        case restaurant
        case washroom

        static let allCases: [Target] = [.gate(5), .restaurant, .washroom]

        var category: SignLabel {
            switch self {
            case .gate: .gate
            case .restaurant: .restaurant
            case .washroom: .washroom
            }
        }

        var title: String {
            switch self {
            case .gate(let number): "Gate \(number)"
            case .restaurant: "Restaurant"
            case .washroom: "Washroom"
            }
        }
    }

    struct Box {
        let target: Target
        let box: SignBoundingBox
        /// The category, or for gates the number the reader saw.
        let label: String
        /// The box a search for this target would pick: the requested gate, or the top-ranked detection.
        let isTarget: Bool
    }

    struct Frame {
        let image: CGImage
        let boxes: [Box]
    }

    enum Source { case testVideo, camera }

    // Settings, chosen before starting.
    /// Targets whose boxes are shown.
    var enabled = Set(Target.allCases)
    var source = Source.testVideo
    var showsRate = false
    /// Fills the screen by cropping the frame's sides, instead of fitting the whole frame with black bars.
    var fillsScreen = false
    private(set) var isRunning = false
    private(set) var frame: Frame?
    /// Processed frames per second over the most recent frames.
    private(set) var detectionRate: Double?
    private(set) var failure: String?
    private let video: TestVideoPlayback
    private let camera: CameraCapture
    /// Models for the test video, and for the live camera (the printed-sign fine-tuned set).
    private let vision: any VisionModelInvoking
    private let liveVision: any VisionModelInvoking
    private var task: Task<Void, Never>?
    private var frameTimes: [ContinuousClock.Instant] = []

    init(video: TestVideoPlayback, camera: CameraCapture, vision: any VisionModelInvoking,
         liveVision: any VisionModelInvoking) {
        self.video = video
        self.camera = camera
        self.vision = vision
        self.liveVision = liveVision
    }

    func start() {
        guard task == nil else { return }
        isRunning = true
        failure = nil
        let (capture, models): (any FrameCapturing, any VisionModelInvoking) = switch source {
        case .testVideo: (video, vision)
        case .camera: (camera, liveVision)
        }
        task = Task {
            defer {
                capture.stop()
                frame = nil
                detectionRate = nil
                frameTimes = []
                isRunning = false
                task = nil
            }
            do {
                try await capture.start()
                if case .testVideo = source { video.restart() }
                while !Task.isCancelled {
                    for try await sample in capture.frames() {
                        try Task.checkCancellation()
                        frame = try await analyze(sample.frame, with: models)
                        recordFrame()
                    }
                }
            } catch {
                if !Task.isCancelled { failure = error.localizedDescription }
            }
        }
    }

    func stop() {
        task?.cancel()
        video.discardFrames()
        camera.discardFrames()
    }

    private func analyze(_ frame: CameraFrame, with vision: any VisionModelInvoking) async throws -> Frame {
        var boxes: [Box] = []
        for target in Target.allCases where enabled.contains(target) {
            let detections = try await vision.detect(frame: frame, category: target.category)
            try Task.checkCancellation()
            guard case .gate(let requested) = target else {
                boxes += detections.enumerated().map { index, box in
                    Box(target: target, box: box, label: target.title, isTarget: index == 0)
                }
                continue
            }
            for box in detections {
                let reading = try await vision.readSign(frame: frame, category: .gate, box: box)
                try Task.checkCancellation()
                let label = switch reading {
                case .gate(let number): "Gate \(number)"
                case .gateDirection(let gates, let arrow): "Gates \(gates.lowerBound)–\(gates.upperBound) \(arrow == .left ? "←" : arrow == .right ? "→" : "↑")"
                case .arrow, nil: "Gate ?"
                }
                boxes.append(Box(target: target, box: box, label: label,
                                 isTarget: reading?.shows(gate: requested) == true))
            }
        }
        return Frame(image: frame.image, boxes: boxes)
    }

    private func recordFrame() {
        let now = ContinuousClock.now
        frameTimes.append(now)
        if frameTimes.count > 10 { frameTimes.removeFirst() }
        guard let first = frameTimes.first, frameTimes.count > 1 else { return }
        detectionRate = Double(frameTimes.count - 1) / ((now - first) / .seconds(1))
    }
}
