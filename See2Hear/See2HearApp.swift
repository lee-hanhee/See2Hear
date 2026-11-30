import Accessibility
import AVFoundation
import Combine
import SwiftUI

@main
struct See2HearApp: App {
    private let camera: CameraCapture
    private let testVideo: TestVideoPlayback
    private let real: SearchCoordinator
    private let test: SearchCoordinator

    init() {
        let camera = CameraCapture()
        let testVideo = TestVideoPlayback()
        let speech = SpeechInterface(listeningHaptics: false)
        // Only one mode runs at a time, so both coordinators share the models and haptics.
        let vision = CoreMLSignRecognizer()
        let haptics = HapticController()
        self.camera = camera
        self.testVideo = testVideo
        real = SearchCoordinator(camera: camera, speech: speech, vision: vision, haptics: haptics)
        // Test mode searches the recorded test video, restarted for every request, instead of the live camera.
        test = SearchCoordinator(camera: testVideo, speech: TestVideoRequests(speech: speech, video: testVideo),
                                 vision: vision, haptics: haptics)
    }

    var body: some Scene {
        WindowGroup { SearchView(real: real, test: test, session: camera.session, testVideo: testVideo.preview) }
    }
}

private enum SearchMode {
    case test, real
}

private struct SearchView: View {
    @Environment(\.scenePhase) private var scenePhase
    let real: SearchCoordinator
    let test: SearchCoordinator
    let session: AVCaptureSession
    let testVideo: TestVideoPreview
    /// The mode started last. Stop, interruptions and automatic resume apply to it.
    @State private var mode = SearchMode.test
    @State private var cameraInterrupted = false
    @State private var audioInterrupted = false

    @ScaledMetric(relativeTo: .largeTitle) private var actionSize: CGFloat = 72

    // Fixed colours keep white text above 7:1 contrast in light and dark mode.
    private static let testColor = Color(red: 0.30, green: 0.10, blue: 0.50)
    private static let realColor = Color(red: 0.0, green: 0.25, blue: 0.70)
    private static let stopColor = Color(red: 0.65, green: 0.05, blue: 0.05)

    private var coordinator: SearchCoordinator { coordinator(for: mode) }

    private func coordinator(for mode: SearchMode) -> SearchCoordinator {
        switch mode {
        case .test: test
        case .real: real
        }
    }

    private var canStart: Bool {
        switch coordinator.phase {
        case .stopped, .suspended: true
        case .starting, .listening, .searching, .reading, .speaking, .stopping: false
        }
    }

    private var status: String {
        switch coordinator.phase {
        case .stopped: "Ready for a new request"
        case .starting: "Starting"
        case .listening: coordinator.isLoadingModel ? "Loading model…" : "Listening for your request"
        case .searching: "Searching for the sign"
        case .reading: "Reading the sign"
        case .speaking: "Speaking the result"
        case .stopping: "Finishing cleanup"
        case .suspended(let reason): reason
        }
    }

    private var isInterrupted: Bool { cameraInterrupted || audioInterrupted }

    var body: some View {
        ZStack(alignment: .bottom) {
            if canStart {
                VStack(spacing: 0) {
                    startButton(.test, title: "Test", detail: "Recorded video", color: Self.testColor)
                    startButton(.real, title: "Real", detail: "Live camera", color: Self.realColor)
                }
                .ignoresSafeArea()
            } else {
                stopButton
            }
            // Debug aid: shows exactly what speech recognition heard. It stays inside the
            // safe area above the home indicator, and taps pass through to the buttons.
            if !coordinator.heardText.isEmpty {
                Text("Heard: \u{201C}\(coordinator.heardText)\u{201D}")
                    .font(.body)
                    .foregroundStyle(.white)
                    .multilineTextAlignment(.center)
                    .lineLimit(3)
                    .truncationMode(.head)
                    .padding(.horizontal, 24)
                    .padding(.bottom, 12)
                    .allowsHitTesting(false)
            }
        }
        .overlay(alignment: .topTrailing) {
            // Stays attached to the session and is only hidden, because attaching or detaching a
            // preview layer reconfigures the capture session on the main thread and stalls taps.
            ScanPreviewView(session: session, testVideo: mode == .test ? testVideo : nil, preview: coordinator.scanPreview,
                            detectionRate: coordinator.detectionRate)
                .padding(12)
                .opacity(coordinator.phase == .searching || coordinator.phase == .reading ? 1 : 0)
                .allowsHitTesting(false)
                .accessibilityHidden(true)
        }
        // The two-finger double-tap stops a session, or starts the mode used last.
        .accessibilityAction(.magicTap) {
            if canStart { start(mode) } else if coordinator.phase != .stopping { coordinator.stop() }
        }
        // The app speaks its own search feedback; VoiceOver only announces why a session ended unexpectedly.
        .onChange(of: coordinator.phase) { _, phase in
            if case .suspended(let reason) = phase {
                AccessibilityNotification.Announcement(reason).post()
            }
        }
        .onChange(of: scenePhase, initial: true) { _, phase in
            if phase == .active { resumeIfAvailable() }
            if phase == .background { coordinator.stop(reason: "App in background.") }
        }
        .onReceive(notifications(AVCaptureSession.wasInterruptedNotification, from: session)) { _ in
            cameraInterrupted = true
            coordinator.stop(reason: "Camera interrupted.")
        }
        .onReceive(notifications(AVCaptureSession.interruptionEndedNotification, from: session)) { _ in
            cameraInterrupted = false
            resumeIfAvailable()
        }
        .onReceive(notifications(AVCaptureSession.runtimeErrorNotification, from: session)) { _ in
            coordinator.stop(reason: "Camera unavailable.")
        }
        .onReceive(notifications(AVAudioSession.interruptionNotification, from: AVAudioSession.sharedInstance())) { notification in
            guard let type = notification.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt else { return }
            audioInterrupted = type == AVAudioSession.InterruptionType.began.rawValue
            if audioInterrupted {
                coordinator.stop(reason: "Audio interrupted.")
            } else {
                resumeIfAvailable()
            }
        }
        .onDisappear {
            test.stop()
            real.stop()
        }
    }

    private func startButton(_ mode: SearchMode, title: String, detail: String, color: Color) -> some View {
        // Only the mode that ended unexpectedly shows its reason.
        let reason: String? = if mode == self.mode, case .suspended(let why) = coordinator.phase { why } else { nil }
        return Button { start(mode) } label: {
            VStack(spacing: 12) {
                Text(title)
                    .font(.system(size: actionSize, weight: .bold, design: .rounded))
                    .lineLimit(1)
                    .minimumScaleFactor(0.4)
                Text(detail)
                    .font(.title2)
                    .minimumScaleFactor(0.6)
                if let reason {
                    Text(reason)
                        .font(.body)
                        .minimumScaleFactor(0.6)
                }
            }
            .multilineTextAlignment(.center)
            .padding(24)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .foregroundStyle(.white)
            .background(color)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(isInterrupted)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Start \(title.lowercased()) mode")
        .accessibilityValue(reason ?? detail)
        .accessibilityHint("Starts listening for a sign request using the \(detail.lowercased())")
        // VoiceOver stays quiet after Start so it doesn't talk over the microphone or the app's speech.
        .accessibilityAddTraits(.startsMediaSession)
    }

    private var stopButton: some View {
        let stopping = coordinator.phase == .stopping
        return Button { coordinator.stop() } label: {
            VStack(spacing: 24) {
                Text(stopping ? "Stopping…" : "Stop")
                    .font(.system(size: actionSize, weight: .bold, design: .rounded))
                    .lineLimit(1)
                    .minimumScaleFactor(0.4)
                Text(status)
                    .font(.title2)
                    .minimumScaleFactor(0.6)
                Text(mode == .test ? "Test · recorded video" : "Real · live camera")
                    .font(.body)
            }
            .multilineTextAlignment(.center)
            .padding(32)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .foregroundStyle(.white)
            .background(Self.stopColor)
            .transaction { $0.animation = nil }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .ignoresSafeArea()
        .disabled(stopping)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(stopping ? "Stopping…" : "Stop")
        .accessibilityValue(status)
        .accessibilityHint("Ends the current session")
    }

    private func notifications(_ name: Notification.Name, from object: AnyObject) -> some Publisher<Notification, Never> {
        NotificationCenter.default.publisher(for: name, object: object).receive(on: DispatchQueue.main)
    }

    private func start(_ mode: SearchMode) {
        guard scenePhase == .active, !isInterrupted else { return }
        // Clears a suspended session in the other mode so automatic resume can't revive it.
        coordinator(for: mode == .test ? .real : .test).stop()
        self.mode = mode
        coordinator(for: mode).start()
    }

    private func resumeIfAvailable() {
        if scenePhase == .active && !isInterrupted { coordinator.resumeIfEnabled() }
    }
}

/// Debug aid: the live camera feed, with the latest detections outlined and the target in yellow.
/// Detections update at the detector's pace, so they can trail the live video slightly.
/// In test mode it shows the test video frames instead of the camera.
private struct ScanPreviewView: View {
    let session: AVCaptureSession
    let testVideo: TestVideoPreview?
    let preview: SearchCoordinator.ScanPreview?
    /// Detector calls per second, shown under the feed.
    let detectionRate: Double?

    var body: some View {
        // Capture frames are 1080 × 1920 when upright, so the preview uses the same 9:16 shape.
        feed
            .aspectRatio(9 / 16, contentMode: .fit)
            .frame(width: 180)
            .background(.black)
            .overlay {
                GeometryReader { geometry in
                    if let preview {
                        ForEach(Array(preview.detections.enumerated()), id: \.offset) { _, box in
                            outline(box, in: geometry.size, color: .white, width: 1)
                        }
                        if let target = preview.target {
                            outline(target, in: geometry.size, color: .yellow, width: 2)
                        }
                    }
                }
            }
            .overlay(alignment: .bottom) {
                if let detectionRate {
                    Text(String(format: "%.1f fps", detectionRate))
                        .font(.caption.monospacedDigit().bold())
                        .foregroundStyle(.yellow)
                        .padding(.horizontal, 4)
                        .background(.black.opacity(0.6))
                        .padding(.bottom, 4)
                }
            }
            .clipShape(RoundedRectangle(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(.white, lineWidth: 2))
    }

    /// The camera preview stays attached in both modes; in test mode the video frame covers it.
    private var feed: some View {
        ZStack {
            CameraPreview(session: session)
            if let testVideo {
                if let image = testVideo.image {
                    Image(decorative: image, scale: 1).resizable()
                } else {
                    Color.black
                }
            }
        }
    }

    private func outline(_ box: SignBoundingBox, in size: CGSize, color: Color, width: CGFloat) -> some View {
        let scaleX = size.width / CGFloat(box.frameWidth)
        let scaleY = size.height / CGFloat(box.frameHeight)
        return Rectangle()
            .stroke(color, lineWidth: width)
            .frame(width: CGFloat(box.width) * scaleX, height: CGFloat(box.height) * scaleY)
            .position(x: (CGFloat(box.x) + CGFloat(box.width) / 2) * scaleX,
                      y: (CGFloat(box.y) + CGFloat(box.height) / 2) * scaleY)
    }
}

/// Shows the capture session directly, independent of frame processing.
private struct CameraPreview: UIViewRepresentable {
    let session: AVCaptureSession

    func makeUIView(context: Context) -> CameraPreviewView { CameraPreviewView(session: session) }
    func updateUIView(_ uiView: CameraPreviewView, context: Context) { uiView.trackRotationIfNeeded() }
}

private final class CameraPreviewView: UIView {
    private let previewLayer = AVCaptureVideoPreviewLayer()
    private var rotation: AVCaptureDevice.RotationCoordinator?
    private var rotationObservation: NSKeyValueObservation?

    init(session: AVCaptureSession) {
        super.init(frame: .zero)
        previewLayer.session = session
        previewLayer.videoGravity = .resizeAspect
        layer.addSublayer(previewLayer)
        trackRotationIfNeeded()
    }

    /// Keeps the preview upright the same way capture keeps model frames upright.
    /// The camera input is added on the first Start, so this retries until it exists.
    func trackRotationIfNeeded() {
        guard rotation == nil,
              let device = previewLayer.session?.inputs.compactMap({ ($0 as? AVCaptureDeviceInput)?.device }).first
        else { return }
        let rotation = AVCaptureDevice.RotationCoordinator(device: device, previewLayer: previewLayer)
        self.rotation = rotation
        rotationObservation = rotation.observe(\.videoRotationAngleForHorizonLevelPreview, options: [.initial, .new]) {
            @Sendable [weak self] coordinator, _ in
            let angle = coordinator.videoRotationAngleForHorizonLevelPreview
            Task { @MainActor [weak self] in self?.applyRotation(angle) }
        }
    }

    required init?(coder: NSCoder) { nil }

    private func applyRotation(_ angle: CGFloat) {
        guard let connection = previewLayer.connection, connection.isVideoRotationAngleSupported(angle) else { return }
        connection.videoRotationAngle = angle
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        previewLayer.frame = bounds
    }
}
