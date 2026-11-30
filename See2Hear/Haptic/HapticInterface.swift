protocol HapticControlling {
    /// Applies guiding or high vibration and returns promptly. Use .off to stop.
    /// Reapplying the current strength keeps the feedback steady, and a new guiding
    /// closeness adjusts the running vibration without restarting its rhythm.
    func apply(_ feedback: HapticFeedback)
}
