import Foundation

enum ConversationError: LocalizedError {
    case invalidResponse

    var errorDescription: String? { "The language model returned an invalid response." }
}

enum ConversationReply {
    case clarify(String)
    case ready(SignQuery)
}

func decodeConversationReply(_ text: String) throws -> ConversationReply {
    struct Reply: Decodable {
        let kind: String
        let message: String?
        let label: String?
        let gateID: Int?
    }

    // A reasoning model may still open with a <think> block, even an empty one, before its JSON.
    var json = text.trimmingCharacters(in: .whitespacesAndNewlines)
    if json.hasPrefix("<think>"), let end = json.range(of: "</think>") {
        json = String(json[end.upperBound...])
    }
    guard let reply = try? JSONDecoder().decode(Reply.self, from: Data(json.utf8)) else {
        throw ConversationError.invalidResponse
    }
    switch reply.kind {
    case "clarify":
        guard let message = reply.message?.trimmingCharacters(in: .whitespacesAndNewlines), !message.isEmpty else {
            throw ConversationError.invalidResponse
        }
        return .clarify(message)
    case "ready":
        guard let label = reply.label.flatMap(SignLabel.init(rawValue:)) else {
            throw ConversationError.invalidResponse
        }
        guard let query = SignQuery(queryID: UUID(), label: label, requestedGateID: reply.gateID) else {
            switch label {
            case .gate:
                return .clarify(reply.gateID == nil
                    ? "Which gate number are you looking for?"
                    : "I can help with gates 1 through 6. Which supported destination would you like?")
            case .washroom, .restaurant:
                throw ConversationError.invalidResponse
            }
        }
        return .ready(query)
    default:
        throw ConversationError.invalidResponse
    }
}

// Inherit the caller's isolation so conversation state stays with its owning task or actor.
func resolveQueryConversation(
    isolation: isolated (any Actor)? = #isolation,
    capture: () async throws -> String,
    respond: (String) async throws -> String,
    speak: (String) async throws -> Void
) async throws -> SignQuery {
    while true {
        try Task.checkCancellation()
        let utterance = try await capture().trimmingCharacters(in: .whitespacesAndNewlines)
        try Task.checkCancellation()
        if utterance.isEmpty { continue }
        // A clear request ("I am looking for gate one") skips the model, which is slower and less reliable.
        if case .matched(let query) = parseQuery(utterance) { return query }
        let response = try await respond(utterance)
        try Task.checkCancellation()
        switch try decodeConversationReply(response) {
        case .clarify(let message):
            try await speak(message)
        case .ready(let query):
            return query
        }
    }
}
