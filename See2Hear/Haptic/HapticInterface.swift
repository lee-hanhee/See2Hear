protocol HapticControlling {
    /// Applies guiding or high vibration and returns promptly. Use .off to stop.
    /// The vibration is a continuous buzz. Reapplying the current strength keeps it steady,
    /// and a new guiding closeness changes its intensity without restarting it.
    func apply(_ feedback: HapticFeedback)
}
