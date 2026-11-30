import Foundation

enum QueryParseOutcome {
    case matched(SignQuery)
    case missingGateNumber
    case unsupported
    case unmatched
}

private let washroomKeywords: Set<String> = [
    "washroom", "washrooms", "bathroom", "bathrooms",
    "restroom", "restrooms", "toilet", "toilets",
    "lavatory", "wc", "mens", "womens", "ladies", "gents"
]

private let restaurantKeywords: Set<String> = [
    "restaurant", "restaurants", "food", "eat",
    "dining", "cafe", "coffee", "lunch", "dinner",
    "breakfast", "snack", "snacks"
]

private let gateKeywords: Set<String> = ["gate", "gates"]

private let numberWords: [String: Int] = [
    "zero": 0, "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6,
    "1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "6th": 6
]

private let postGateHomophones: [String: Int] = [
    "won": 1, "to": 2, "too": 2, "for": 4
]

func parseQuery(_ transcript: String) -> QueryParseOutcome {
    let tokens = transcript
        .lowercased()
        .replacingOccurrences(of: "'", with: "")
        .components(separatedBy: CharacterSet.alphanumerics.inverted)
        .filter { !$0.isEmpty }

    guard !tokens.isEmpty else { return .unmatched }

    let gateIndex = tokens.firstIndex(where: { gateKeywords.contains($0) })
    let hasWashroom = tokens.contains(where: { washroomKeywords.contains($0) })
    let hasRestaurant = tokens.contains(where: { restaurantKeywords.contains($0) })

    let matchedCategories = [gateIndex != nil, hasWashroom, hasRestaurant].filter { $0 }.count
    guard matchedCategories == 1 else {
        return .unmatched
    }

    if let gateIndex {
        if let gateNumber = extractGateNumber(from: tokens, gateIndex: gateIndex) {
            guard let query = SignQuery(queryID: UUID(), label: .gate, requestedGateID: gateNumber) else {
                return .unsupported
            }
            return .matched(query)
        }
        return .missingGateNumber
    }

    if hasWashroom {
        return .matched(SignQuery(queryID: UUID(), label: .washroom)!)
    }

    return .matched(SignQuery(queryID: UUID(), label: .restaurant)!)
}

/// Extracts a gate number only when it immediately follows "gate" (or "gate number <N>").
private func extractGateNumber(from tokens: [String], gateIndex: Int) -> Int? {
    let nextIndex = gateIndex + 1
    guard nextIndex < tokens.count else { return nil }

    var numberIndex = nextIndex
    if ["number", "no", "num"].contains(tokens[nextIndex]) { numberIndex += 1 }
    guard numberIndex < tokens.count else { return nil }
    let token = tokens[numberIndex]
    return Int(token) ?? numberWords[token] ?? postGateHomophones[token]
}

/// Adaptive silence delay in seconds after the most recent word:
/// - 0.8s once a complete query is matched (washroom, restaurant, or gate with number)
/// - 2.0s when waiting for a gate number after "gate" or for a full utterance
func silenceDelay(for transcript: String) -> TimeInterval {
    switch parseQuery(transcript) {
    case .matched, .unsupported:
        return 0.8
    case .missingGateNumber, .unmatched:
        return 2.0
    }
}
