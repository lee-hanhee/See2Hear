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
    private let realBeep: SearchCoordinator
    private let testBeep: SearchCoordinator
    private let boxes: BoxPreviewSession

    init() {
        let camera = CameraCapture()
        let testVideo = TestVideoPlayback()
        let speech = SpeechInterface(listeningHaptics: false)
        // Only one mode runs at a time, so both coordinators share the models and haptics.
        let vision = CoreMLSignRecognizer()
        // Live-camera modes use the detectors and sign readers fine-tuned on the printed signs
        // (vision_experiments/printed/models/coreml); test-video modes keep the original models.
        let liveVision = CoreMLSignRecognizer(variant: "_printed")
        let haptics = HapticController()
        self.camera = camera
        self.testVideo = testVideo
        real = SearchCoordinator(camera: camera, speech: speech, vision: liveVision, haptics: haptics)
        // Test mode searches the recorded test video, restarted for every request, instead of the live camera.
        test = SearchCoordinator(camera: testVideo, speech: TestVideoRequests(speech: speech, video: testVideo),
                                 vision: vision, haptics: haptics)
        // Beep modes: confirm the spoken request, then only buzz while the target is centered.
        realBeep = SearchCoordinator(camera: camera, speech: speech, vision: liveVision, haptics: haptics, behavior: .beep)
        testBeep = SearchCoordinator(camera: testVideo, speech: TestVideoRequests(speech: speech, video: testVideo),
                                     vision: vision, haptics: haptics, behavior: .beep)
        // Boxes-only mode: detections for a chosen target on the test video, with no speech or haptics.
        boxes = BoxPreviewSession(video: testVideo, camera: camera, vision: vision, liveVision: liveVision)
    }

    var body: some Scene {
        WindowGroup {
            SearchView(real: real, test: test, realBeep: realBeep, testBeep: testBeep, boxes: boxes,
                       session: camera.session, testVideo: testVideo.preview)
        }
    }
}

private enum SearchMode: CaseIterable {
    case test, real, testBeep, realBeep

    var usesTestVideo: Bool {
        switch self {
        case .test, .testBeep: true
        case .real, .realBeep: false
        }
    }

    var summary: String {
        switch self {
        case .test: "Test · recorded video"
        case .real: "Real · live camera"
        case .testBeep: "Beep test · recorded video"
        case .realBeep: "Beep real · live camera"
        }
    }
}

private struct SearchView: View {
    @Environment(\.scenePhase) private var scenePhase
    let real: SearchCoordinator
    let test: SearchCoordinator
    let realBeep: SearchCoordinator
    let testBeep: SearchCoordinator
    let boxes: BoxPreviewSession
    let session: AVCaptureSession
    let testVideo: TestVideoPreview
    /// The mode started last. Stop, interruptions and automatic resume apply to it.
    @State private var mode = SearchMode.test
    @State private var cameraInterrupted = false
    @State private var audioInterrupted = false
    @State private var showingBoxesSettings = false

    @ScaledMetric(relativeTo: .largeTitle) private var actionSize: CGFloat = 72

    // Fixed colours keep white text above 7:1 contrast in light and dark mode.
    private static let testColor = Color(red: 0.30, green: 0.10, blue: 0.50)
    private static let realColor = Color(red: 0.0, green: 0.25, blue: 0.70)
    private static let stopColor = Color(red: 0.65, green: 0.05, blue: 0.05)
    private static let boxesColor = Color(red: 0.0, green: 0.36, blue: 0.30)
    private static let testBeepColor = Color(red: 0.45, green: 0.22, blue: 0.0)
    private static let realBeepColor = Color(red: 0.45, green: 0.0, blue: 0.30)

    private var coordinator: SearchCoordinator { coordinator(for: mode) }

    private func coordinator(for mode: SearchMode) -> SearchCoordinator {
        switch mode {
        case .test: test
        case .real: real
        case .testBeep: testBeep
        case .realBeep: realBeep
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
        case .listening: coordinator.listeningStatus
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
            if boxes.isRunning {
                BoxPreviewScreen(boxes: boxes)
            } else if showingBoxesSettings {
                BoxSettingsScreen(boxes: boxes, startColor: Self.boxesColor) { start in
                    showingBoxesSettings = false
                    if start { boxes.start() }
                }
            } else if canStart {
                VStack(spacing: 0) {
                    startButton(.test, title: "Test", detail: "Recorded video", color: Self.testColor)
                    startButton(.real, title: "Real", detail: "Live camera", color: Self.realColor)
                    startButton(.testBeep, title: "Beep Test", detail: "Recorded video, buzzes when centered",
                                color: Self.testBeepColor)
                    startButton(.realBeep, title: "Beep Real", detail: "Live camera, buzzes when centered",
                                color: Self.realBeepColor)
                    boxesButton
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
            ScanPreviewView(session: session, testVideo: mode.usesTestVideo ? testVideo : nil, preview: coordinator.scanPreview,
                            detectionRate: coordinator.detectionRate, zone: coordinator.targetZone)
                .padding(12)
                // Visible for the whole session, including while the app listens or speaks.
                .opacity(canStart ? 0 : 1)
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
            if phase == .background {
                boxes.stop()
                coordinator.stop(reason: "App in background.")
            }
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
            for mode in SearchMode.allCases { coordinator(for: mode).stop() }
            boxes.stop()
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

    private var boxesButton: some View {
        Button { showingBoxesSettings = true } label: {
            VStack(spacing: 12) {
                Text("Boxes")
                    .font(.system(size: actionSize, weight: .bold, design: .rounded))
                    .lineLimit(1)
                    .minimumScaleFactor(0.4)
                Text(boxes.failure ?? "Full-screen detections to record")
                    .font(.title2)
                    .minimumScaleFactor(0.6)
            }
            .multilineTextAlignment(.center)
            .padding(24)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .foregroundStyle(.white)
            .background(Self.boxesColor)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(isInterrupted)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Start boxes mode")
        .accessibilityValue(boxes.failure ?? "Shows detections on the test video without speech")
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
                Text(mode.summary)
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
        // Clears a suspended session in the other modes so automatic resume can't revive it.
        for other in SearchMode.allCases where other != mode { coordinator(for: other).stop() }
        self.mode = mode
        coordinator(for: mode).start()
    }

    private func resumeIfAvailable() {
        if scenePhase == .active && !isInterrupted { coordinator.resumeIfEnabled() }
    }
}

/// Debug aid: each frame the detector processed, with its detections outlined and the target in yellow,
/// so boxes always line up with the image they came from. Between searches it shows the live feed
/// (the camera, or the test video in test mode).
private struct ScanPreviewView: View {
    let session: AVCaptureSession
    let testVideo: TestVideoPreview?
    let preview: SearchCoordinator.ScanPreview?
    /// Detector calls per second, shown under the feed.
    let detectionRate: Double?
    /// Where the target's center has to be; drawn as a light box, with the center dot green inside it.
    let zone: (x: ClosedRange<Double>, y: ClosedRange<Double>)

    var body: some View {
        // Capture frames are 1080 × 1920 when upright, so the preview uses the same 9:16 shape.
        feed
            .aspectRatio(9 / 16, contentMode: .fit)
            .frame(width: 180)
            .background(.black)
            .overlay {
                GeometryReader { geometry in
                    readyZone(in: geometry.size)
                    if let preview {
                        ForEach(Array(preview.detections.enumerated()), id: \.offset) { _, box in
                            outline(box, in: geometry.size, color: .white, width: 1)
                        }
                        if let target = preview.target {
                            outline(target, in: geometry.size, color: .yellow, width: 2)
                            centerDot(target, in: geometry.size)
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

    /// The camera preview stays attached in both modes; the test video and processed frames cover it.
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
            if let preview {
                Image(decorative: preview.image, scale: 1).resizable()
            }
        }
    }

    /// The zone the target's center must stay in for the sign to be read.
    private func readyZone(in size: CGSize) -> some View {
        let width = (zone.x.upperBound - zone.x.lowerBound) * size.width
        let height = (zone.y.upperBound - zone.y.lowerBound) * size.height
        return Rectangle()
            .fill(.white.opacity(0.15))
            .overlay(Rectangle().stroke(.white.opacity(0.5), lineWidth: 1))
            .frame(width: width, height: height)
            .position(x: (zone.x.lowerBound * size.width) + width / 2, y: (zone.y.lowerBound * size.height) + height / 2)
    }

    /// The target box's center: green inside the ready zone, red outside it.
    private func centerDot(_ box: SignBoundingBox, in size: CGSize) -> some View {
        Circle()
            .fill(box.isCentered(in: zone) ? Color.green : Color.red)
            .overlay(Circle().stroke(.black, lineWidth: 1))
            .frame(width: 8, height: 8)
            .position(x: box.centerFraction.x * size.width, y: box.centerFraction.y * size.height)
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

/// Boxes mode settings, chosen before the full-screen view starts.
private struct BoxSettingsScreen: View {
    @Bindable var boxes: BoxPreviewSession
    let startColor: Color
    /// Called with `true` to start, `false` to go back.
    let finish: (Bool) -> Void

    var body: some View {
        NavigationStack {
            Form {
                Section("Signs") {
                    ForEach(BoxPreviewSession.Target.allCases, id: \.self) { target in
                        Toggle(target.title, isOn: Binding(
                            get: { boxes.enabled.contains(target) },
                            set: { if $0 { boxes.enabled.insert(target) } else { boxes.enabled.remove(target) } }
                        ))
                        .tint(BoxPreviewScreen.color(target))
                    }
                }
                Section("Source") {
                    Picker("Source", selection: $boxes.source) {
                        Text("Test video").tag(BoxPreviewSession.Source.testVideo)
                        Text("Live camera").tag(BoxPreviewSession.Source.camera)
                    }
                    .pickerStyle(.segmented)
                }
                Section {
                    Toggle("Fill screen (crops the sides)", isOn: $boxes.fillsScreen)
                    Toggle("Show fps", isOn: $boxes.showsRate)
                } footer: {
                    Text("While it runs, tap anywhere to stop.")
                }
                Section {
                    Button { finish(true) } label: {
                        Text("Start")
                            .font(.title2.bold())
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 8)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(startColor)
                    .disabled(boxes.enabled.isEmpty)
                }
            }
            .navigationTitle("Boxes")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Back") { finish(false) } }
            }
        }
    }
}

/// Boxes mode: each processed frame full screen with its boxes and nothing else, for screen recording.
/// Each target has its own color; the box a search would pick is thicker. Tap anywhere to stop.
private struct BoxPreviewScreen: View {
    let boxes: BoxPreviewSession

    var body: some View {
        ZStack {
            // The frame sits in an overlay so a filled (cropped) frame stays centered and is clipped to the screen.
            Color.black.overlay {
                if let frame = boxes.frame {
                    Image(decorative: frame.image, scale: 1)
                        .resizable()
                        .aspectRatio(9 / 16, contentMode: boxes.fillsScreen ? .fill : .fit)
                        .overlay {
                            GeometryReader { geometry in
                                ForEach(Array(frame.boxes.enumerated()), id: \.offset) { _, item in
                                    outline(item, in: geometry.size)
                                }
                            }
                        }
                } else {
                    ProgressView().tint(.white)
                }
            }
            .clipped()
            if boxes.showsRate, let rate = boxes.detectionRate {
                Text(String(format: "%.1f fps", rate))
                    .font(.caption.monospacedDigit().bold())
                    .foregroundStyle(.white)
                    .padding(4)
                    .background(.black.opacity(0.5))
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                    .padding(.top, 8)
                    .padding(.leading, 8)
            }
        }
        .clipped()
        .ignoresSafeArea()
        .statusBarHidden(true)
        .persistentSystemOverlays(.hidden)
        .contentShape(Rectangle())
        .onTapGesture { boxes.stop() }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Boxes view")
        .accessibilityHint("Double-tap to stop")
        .accessibilityAddTraits(.isButton)
    }

    static func color(_ target: BoxPreviewSession.Target) -> Color {
        switch target {
        case .gate: .cyan
        case .restaurant: .orange
        case .washroom: .green
        }
    }

    private func outline(_ item: BoxPreviewSession.Box, in size: CGSize) -> some View {
        let box = item.box
        let scaleX = size.width / CGFloat(box.frameWidth)
        let scaleY = size.height / CGFloat(box.frameHeight)
        let color = Self.color(item.target)
        return Rectangle()
            .stroke(color, lineWidth: item.isTarget ? 5 : 2)
            .overlay(alignment: .topLeading) {
                Text(item.label)
                    .font(.caption.bold())
                    .foregroundStyle(.black)
                    .padding(.horizontal, 4)
                    .background(color)
                    .fixedSize()
                    .offset(y: -18)
            }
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
