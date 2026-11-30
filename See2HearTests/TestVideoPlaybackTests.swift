import Testing
@testable import See2Hear

struct TestVideoPlaybackTests {
    @Test func deliversUprightFramesPausesAndRewindsPerRequest() async throws {
        let video = TestVideoPlayback()
        try await video.start()
        defer { video.stop() }

        let first = try await nextFrame(video)
        #expect(first.frame.widthPixels == 1080 && first.frame.heightPixels == 1920)

        try await Task.sleep(for: .seconds(1))
        let later = try await nextFrame(video)
        #expect(later.timestamp > TestVideoPlayback.playbackRate)

        // A pause holds the video position, so playback continues from about where it stopped.
        video.setPaused(true)
        try await Task.sleep(for: .seconds(1))
        video.setPaused(false)
        let resumed = try await nextFrame(video)
        #expect(resumed.timestamp > later.timestamp && resumed.timestamp - later.timestamp < 0.5)

        video.restart()
        let rewound = try await nextFrame(video)
        #expect(rewound.timestamp < 0.5)
    }

    private func nextFrame(_ video: TestVideoPlayback) async throws -> CapturedFrame {
        for try await sample in video.frames() { return sample }
        throw CaptureError.unavailable
    }
}
