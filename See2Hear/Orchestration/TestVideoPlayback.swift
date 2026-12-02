import AVFoundation
import CoreImage
import ImageIO
import Observation

enum TestVideoError: LocalizedError {
    case missing, unreadable

    var errorDescription: String? {
        switch self {
        case .missing: "The test video is not in the app bundle."
        case .unreadable: "The test video could not be read."
        }
    }
}

/// Test mode: replays the recorded test video in place of the live camera.
/// Playback starts with the first frame request after `restart()`, runs at `playbackRate` and loops,
/// so a slow detector skips frames just as it would with the camera.
/// Reading, conversion and stream changes run on the same serial queue.
final class TestVideoPlayback: FrameCapturing, @unchecked Sendable {
    static let resourceName = "IMG_8458"
    static let resourceExtension = "MOV"
    /// Video seconds played per wall-clock second. Frame timestamps stay in video time.
    static let playbackRate = 0.7

    /// Debug aid: the frame most recently handed to the search.
    let preview = TestVideoPreview()

    private struct Video: @unchecked Sendable {
        let asset: AVURLAsset
        let track: AVAssetTrack
        let orientation: CGImagePropertyOrientation
        let duration: Double
        let frameInterval: Double
    }

    private typealias Frame = (time: Double, buffer: CMSampleBuffer)

    /// Seeking ahead is cheaper than decoding every skipped frame once the gap is this long.
    private static let maximumSkip = 0.5
    private let queue = DispatchQueue(label: "See2Hear.TestVideoPlayback")
    private let context = CIContext()
    private var video: Video?
    private var timer: DispatchSourceTimer?
    /// When video time zero played; `nil` until the next frame request.
    private var origin: ContinuousClock.Instant?
    /// When the current pause began; the origin moves forward by the paused time on resume.
    private var pausedAt: ContinuousClock.Instant?
    private var reader: AVAssetReader?
    private var output: AVAssetReaderTrackOutput?
    /// A decoded frame that is still ahead of the playback position.
    private var pending: Frame?
    /// Video time of the last frame that was delivered or skipped.
    private var position = 0.0
    private var consumer: AsyncThrowingStream<CapturedFrame, Error>.Continuation?

    func start() async throws {
        let video = try await Self.loadVideo()
        try Task.checkCancellation()
        queue.async {
            self.video = video
            self.timer?.cancel()
            let timer = DispatchSource.makeTimerSource(queue: self.queue)
            timer.schedule(deadline: .now(), repeating: video.frameInterval / Self.playbackRate)
            timer.setEventHandler { [weak self] in self?.tick() }
            timer.resume()
            self.timer = timer
        }
    }

    /// Rewinds to the beginning; playback resumes with the next frame request.
    func restart() {
        queue.async {
            self.origin = nil
            self.pausedAt = nil
            self.closeReader()
        }
    }

    func setPaused(_ paused: Bool) {
        queue.async {
            if paused {
                if self.pausedAt == nil { self.pausedAt = .now }
            } else if let pausedAt = self.pausedAt {
                self.pausedAt = nil
                self.origin = self.origin.map { $0 + (.now - pausedAt) }
            }
        }
    }

    func frames() -> AsyncThrowingStream<CapturedFrame, Error> {
        AsyncThrowingStream(bufferingPolicy: .bufferingNewest(1)) { sink in
            queue.async {
                self.consumer?.finish()
                guard self.timer != nil else {
                    sink.finish(throwing: CaptureError.unavailable)
                    return
                }
                if self.origin == nil { self.origin = .now }
                self.consumer = sink
            }
        }
    }

    func discardFrames() {
        queue.async { self.finishStream() }
    }

    func stop() {
        queue.async {
            self.finishStream()
            self.timer?.cancel()
            self.timer = nil
            self.origin = nil
            self.pausedAt = nil
            self.closeReader()
        }
    }

    private static func loadVideo() async throws -> Video {
        guard let url = Bundle.main.url(forResource: resourceName, withExtension: resourceExtension)
        else { throw TestVideoError.missing }
        let asset = AVURLAsset(url: url)
        guard let track = try await asset.loadTracks(withMediaType: .video).first else { throw TestVideoError.unreadable }
        let (transform, frameRate) = try await track.load(.preferredTransform, .nominalFrameRate)
        let duration = try await asset.load(.duration).seconds
        guard frameRate > 0, duration.isFinite, duration > 0 else { throw TestVideoError.unreadable }
        // Recordings store sensor-oriented pixels plus a display rotation; frames must be upright.
        let quarterTurns = Int((atan2(transform.b, transform.a) / (.pi / 2)).rounded())
        let orientations: [CGImagePropertyOrientation] = [.up, .right, .down, .left]
        return Video(asset: asset, track: track, orientation: orientations[(quarterTurns % 4 + 4) % 4],
                     duration: duration, frameInterval: 1 / Double(frameRate))
    }

    private func tick() {
        guard consumer != nil, pausedAt == nil, let video, let origin else { return }
        let elapsed = (ContinuousClock.now - origin) / .seconds(1) * Self.playbackRate
        let loopStart = (elapsed / video.duration).rounded(.down) * video.duration
        do {
            guard let frame = try newestFrame(at: elapsed - loopStart, in: video) else { return }
            deliver(frame.buffer, timestamp: loopStart + frame.time, orientation: video.orientation)
        } catch {
            finishStream(throwing: error)
        }
    }

    /// Returns the newest frame at or before `target` that has not been delivered or skipped yet.
    private func newestFrame(at target: Double, in video: Video) throws -> Frame? {
        if output == nil || target < position || target - position > Self.maximumSkip {
            try openReader(at: target, in: video)
        }
        var newest: Frame?
        while true {
            if pending == nil { pending = try readFrame() }
            guard let frame = pending, frame.time <= target else { break }
            newest = frame
            position = frame.time
            pending = nil
        }
        return newest
    }

    private func openReader(at time: Double, in video: Video) throws {
        closeReader()
        let reader = try AVAssetReader(asset: video.asset)
        let output = AVAssetReaderTrackOutput(track: video.track, outputSettings: [
            kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA
        ])
        output.alwaysCopiesSampleData = false
        reader.timeRange = CMTimeRange(start: CMTime(seconds: time, preferredTimescale: 600), duration: .positiveInfinity)
        guard reader.canAdd(output) else { throw TestVideoError.unreadable }
        reader.add(output)
        guard reader.startReading() else { throw TestVideoError.unreadable }
        self.reader = reader
        self.output = output
        position = time
    }

    /// Returns `nil` at the end of the video.
    private func readFrame() throws -> Frame? {
        guard let reader, let output else { return nil }
        guard let buffer = output.copyNextSampleBuffer() else {
            if reader.status == .failed { throw TestVideoError.unreadable }
            return nil
        }
        return (buffer.presentationTimeStamp.seconds, buffer)
    }

    private func closeReader() {
        reader?.cancelReading()
        reader = nil
        output = nil
        pending = nil
    }

    private func deliver(_ buffer: CMSampleBuffer, timestamp: Double, orientation: CGImagePropertyOrientation) {
        guard let consumer else { return }
        guard let pixels = CMSampleBufferGetImageBuffer(buffer) else {
            finishStream(throwing: CaptureError.frame)
            return
        }
        let image = CIImage(cvPixelBuffer: pixels).oriented(orientation)
        guard let rgb = context.createCGImage(image, from: image.extent) else {
            finishStream(throwing: CaptureError.frame)
            return
        }
        consumer.yield(CapturedFrame(frame: CameraFrame(image: rgb), timestamp: timestamp))
        Task { @MainActor [preview] in preview.image = rgb }
    }

    private func finishStream(throwing error: Error? = nil) {
        consumer?.finish(throwing: error)
        consumer = nil
    }
}

/// Debug aid: the latest test-video frame, shown in place of the camera preview.
@MainActor
@Observable
final class TestVideoPreview {
    var image: CGImage?

    nonisolated init() {}
}

/// Test mode: rewinds the test video whenever the speech subsystem returns a request,
/// so every search starts from the beginning of the recording.
@MainActor
final class TestVideoRequests: SpeechInterfacing {
    private let speech: any SpeechInterfacing
    private let video: TestVideoPlayback

    init(speech: any SpeechInterfacing, video: TestVideoPlayback) {
        self.speech = speech
        self.video = video
    }

    var isLoadingModel: Bool { speech.isLoadingModel }
    var activity: SpeechActivity { speech.activity }
    var heardText: String { speech.heardText }

    func listenForQuery() async throws -> SignQuery? {
        let query = try await speech.listenForQuery()
        if query != nil { video.restart() }
        return query
    }

    func greet() async throws {
        try await speech.greet()
    }

    func speak(_ feedback: SpeechFeedback) async throws {
        try await speech.speak(feedback)
    }
}
