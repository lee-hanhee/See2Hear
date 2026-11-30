struct HapticFeedback {
    enum Strength: Equatable {
        case off
        /// A candidate is visible. Closeness runs linearly from 0 (at a frame corner) to 1 (centered),
        /// and the vibration strengthens with it.
        case guiding(closeness: Double)
        /// The sign is locked and being read.
        case high
    }

    let strength: Strength
}
