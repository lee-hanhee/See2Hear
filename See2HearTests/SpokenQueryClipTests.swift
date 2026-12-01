import Foundation
import MLX
import MLXLLM
import MLXLMCommon
import Speech
import Testing
@testable import See2Hear

// Runs the round 2 spoken-query clips (test_tts/round2/clips) through on-device speech recognition,
// the app's real parser and conversation loop, and the app's real on-device LLM.
// These tests are opt-in because they download the model and take a long time:
//   TEST_RUNNER_S2H_SPOKEN_CLIPS=1 TEST_RUNNER_S2H_RESULTS_DIR=<dir> xcodebuild test ...
// Each test writes one JSON file of raw per-clip records; test_tts/round2 scoring reads them.

private enum SpokenClipEnvironment {
    static let enabled = ProcessInfo.processInfo.environment["S2H_SPOKEN_CLIPS"] == "1"

    static var resultsDirectory: URL {
        if let path = ProcessInfo.processInfo.environment["S2H_RESULTS_DIR"], !path.isEmpty {
            return URL(filePath: path, directoryHint: .isDirectory)
        }
        return FileManager.default.temporaryDirectory
    }
}

private final class SpokenClipResources {}

struct SpokenClip: Decodable {
    struct Expected: Decodable {
        let kind: String      // "ready", "clarify" or "none"
        let label: String?    // "washroom", "restaurant" or "gate"
        let gateID: Int?
    }

    let file, voice, id, caseID, text, rubricLabel: String
    let turn: Int
    let expected: Expected
    let needsMicrophone: Bool
    let seconds: Double

    static var folder: URL {
        get throws {
            // The voice folders are copied whole ("Apply Once to Folder"), so they sit at the bundle root.
            try #require(Bundle(for: SpokenClipResources.self).resourceURL)
        }
    }

    static func load() throws -> [SpokenClip] {
        try JSONDecoder().decode([SpokenClip].self, from: Data(contentsOf: folder.appending(path: "manifest.json")))
    }

    var audibleText: String { audibleWords(of: text) }
}

/// The words a listener can actually hear: drops the pause marker "|" and masked "[...]" words.
private func audibleWords(of text: String) -> String {
    text.replacing(/\[[^\]]*\]/, with: "")
        .replacing("|", with: "")
        .split(separator: " ")
        .joined(separator: " ")
}

/// Lowercased words without punctuation, to tell a misheard word from a dropped "?" or comma.
private func spokenWords(_ text: String) -> [String] {
    text.lowercased()
        .replacing("'", with: "")
        .split { !$0.isLetter && !$0.isNumber }
        .map(String.init)
}

// MARK: - App configuration copied from SpeechInterface

/// Copied verbatim from the private `SpeechInterface.llmInstructions` in
/// See2Hear/Language/SpeechInterface.swift. Keep in sync if the app prompt changes.
private let appLLMInstructions = """
You help airport passengers find a washroom, a restaurant, or a gate numbered 1 through 6.
Reply with one JSON object only.
For a washroom or bathroom request, reply {"kind":"ready","label":"washroom"}.
For a restaurant or food request, reply {"kind":"ready","label":"restaurant"}.
For a gate request with a number, reply {"kind":"ready","label":"gate","gateID":1}, using the number the passenger gave.
If a gate number is missing, reply {"kind":"clarify","message":"Which gate number?"}.
If the request is unclear or unsupported, reply {"kind":"clarify","message":"Would you like a washroom, a restaurant, or a gate from 1 to 6?"}.
Remember the conversation. Use a short answer to fill in missing information. Honor corrections.
A washroom or restaurant request is already complete. Answer the passenger's actual request.
"""

/// Same as `SpeechInterface.mlxCacheLimitBytes` (private).
private let appMLXCacheLimitBytes = 20 * 1024 * 1024

private func appModelID() async -> String {
    await MainActor.run { SpeechInterface.defaultModelID }
}

private func loadAppModel() async throws -> ModelContainer {
    Memory.cacheLimit = appMLXCacheLimitBytes
    return try await loadModelContainer(id: appModelID())
}

// MARK: - Speech recognition

private struct TranscriptionTimeout: LocalizedError {
    var errorDescription: String? { "Speech recognition did not finish within 60 seconds." }
}

/// Resumes a continuation exactly once from the recognizer callback or the timeout.
private final class TranscriptionResult: @unchecked Sendable {
    private let lock = NSLock()
    private var continuation: CheckedContinuation<String, Error>?
    var task: SFSpeechRecognitionTask?

    init(_ continuation: CheckedContinuation<String, Error>) {
        self.continuation = continuation
    }

    func resume(with result: Result<String, Error>) {
        lock.lock()
        let continuation = continuation
        self.continuation = nil
        lock.unlock()
        continuation?.resume(with: result)
    }

    func timeOut() {
        task?.cancel()
        resume(with: .failure(TranscriptionTimeout()))
    }
}

/// Uses the app's recognizer settings: en-US and on-device recognition only.
private func transcribe(_ url: URL) async throws -> String {
    guard let recognizer = SFSpeechRecognizer(locale: Locale(identifier: "en-US")), recognizer.isAvailable else {
        throw SpeechError.recognizerUnavailable
    }
    let request = SFSpeechURLRecognitionRequest(url: url)
    request.requiresOnDeviceRecognition = true
    request.shouldReportPartialResults = false

    return try await withCheckedThrowingContinuation { continuation in
        let result = TranscriptionResult(continuation)
        result.task = recognizer.recognitionTask(with: request) { recognition, error in
            if let recognition, recognition.isFinal {
                result.resume(with: .success(recognition.bestTranscription.formattedString))
            } else if let error {
                result.resume(with: .failure(error))
            }
        }
        DispatchQueue.global().asyncAfter(deadline: .now() + 60) { result.timeOut() }
    }
}

/// kAFAssistantErrorDomain 1110: the recognizer heard no speech. The app treats this as an empty utterance.
private func isNoSpeechError(_ error: Error) -> Bool {
    let error = error as NSError
    return error.domain == "kAFAssistantErrorDomain" && error.code == 1110
}

private func requestSpeechAuthorization() async -> SFSpeechRecognizerAuthorizationStatus {
    await withCheckedContinuation { continuation in
        SFSpeechRecognizer.requestAuthorization { continuation.resume(returning: $0) }
    }
}

// MARK: - Conversation replay

/// What one turn of a replayed conversation did.
struct SpokenTurnOutcome: Codable {
    /// "ready", "clarify", "invalidResponse", "emptyTranscript", "needsLLM", "error", or "notRun".
    var result = "notRun"
    /// "parser" or "LLM" for turns that reached a decision.
    var decidedBy: String?
    var rawReply: String?
    var label: String?
    var gateID: Int?
    var message: String?
    var error: String?
}

private struct ConversationStopped: Error {}

/// Feeds `utterances` to the app's `resolveQueryConversation`, with the app's model and prompt in `respond`.
/// Stops at the first turn whose result kind differs from the clip's expected kind.
/// Without a `container` (the Simulator), a turn the parser does not decide stops as "needsLLM".
private func replayConversation(
    turns: [SpokenClip],
    utterances: [String],
    container: ModelContainer?
) async -> [SpokenTurnOutcome] {
    var outcomes = Array(repeating: SpokenTurnOutcome(), count: turns.count)
    var current = -1
    // Fresh history per conversation, built the same way as SpeechInterface.resolveConversation.
    var history: [Chat.Message] = []
    defer { if container != nil { Memory.clearCache() } }

    do {
        let query = try await resolveQueryConversation(
            capture: {
                // The previous turn ended in a spoken clarification. Continue only if one was expected.
                if current >= 0, turns[current].expected.kind != "clarify" { throw ConversationStopped() }
                current += 1
                guard current < turns.count else { throw ConversationStopped() }
                let utterance = utterances[current]
                if utterance.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                    // The app would listen again; here the turn has failed, so the conversation stops.
                    outcomes[current].result = "emptyTranscript"
                    throw ConversationStopped()
                }
                outcomes[current].decidedBy = "parser"
                return utterance
            },
            respond: { utterance in
                guard let container else {
                    outcomes[current].decidedBy = nil
                    outcomes[current].result = "needsLLM"
                    throw ConversationStopped()
                }
                outcomes[current].decidedBy = "LLM"
                let session = ChatSession(
                    container,
                    instructions: appLLMInstructions,
                    history: history,
                    generateParameters: GenerateParameters(maxTokens: 256, temperature: 0.0)
                )
                do {
                    let reply = try await session.respond(to: utterance)
                    await session.synchronize()
                    history.append(.user(utterance))
                    history.append(.assistant(reply))
                    outcomes[current].rawReply = reply
                    return reply
                } catch {
                    await session.synchronize()
                    throw error
                }
            },
            speak: { message in
                outcomes[current].result = "clarify"
                outcomes[current].message = message
            }
        )
        outcomes[current].result = "ready"
        outcomes[current].label = query.label.rawValue
        outcomes[current].gateID = query.requestedGateID
    } catch is ConversationStopped {
    } catch ConversationError.invalidResponse {
        outcomes[current].result = "invalidResponse"
    } catch {
        outcomes[max(current, 0)].result = "error"
        outcomes[max(current, 0)].error = String(describing: error)
    }
    return outcomes
}

// MARK: - Records

/// One manifest entry with everything the scoring step needs.
struct SpokenClipRecord: Codable {
    let file, voice, id, caseID, text, rubricLabel: String
    let turn: Int
    let expectedKind: String
    let expectedLabel: String?
    let expectedGateID: Int?
    let needsMicrophone: Bool
    /// What on-device speech recognition heard; nil when recognition failed.
    var transcript: String?
    var transcriptionError: String?
    /// What was fed to the conversation: the transcript, or the audible manifest text when recognition failed.
    var utterance: String?
    var utteranceFromManifest = false
    /// The pipeline run on `utterance`.
    var outcome = SpokenTurnOutcome()
    /// The same conversation replayed on the audible manifest text, used to tell recognition errors apart.
    var textReplay: SpokenTurnOutcome?

    init(_ clip: SpokenClip) {
        file = clip.file
        voice = clip.voice
        id = clip.id
        caseID = clip.caseID
        text = clip.text
        rubricLabel = clip.rubricLabel
        turn = clip.turn
        expectedKind = clip.expected.kind
        expectedLabel = clip.expected.label
        expectedGateID = clip.expected.gateID
        needsMicrophone = clip.needsMicrophone
    }
}

private func turnMatchesExpected(_ outcome: SpokenTurnOutcome, kind: String, label: String?, gateID: Int?) -> Bool {
    switch kind {
    case "ready":
        outcome.result == "ready" && outcome.label == label && outcome.gateID == gateID
    case "clarify":
        outcome.result == "clarify"
    default:
        false
    }
}

/// One row of results.csv.
struct SpokenClipScore {
    var status: String
    var stage = ""
    var message = ""
    var actual = ""
}

/// Whether a clarification means what the rubric label asks for (rubric.md, Labels table).
func isGoodQuestion(_ message: String, for rubricLabel: String) -> Bool {
    let text = message.lowercased()
    let asksGateNumber = text.contains("gate number") || text.contains("which gate")
    let listsDestinations = text.contains("washroom") && text.contains("restaurant") && text.contains("gate")
    let statesGateRange = text.contains("1 to 6") || text.contains("1 through 6") || text.contains("one to six")
    switch rubricLabel {
    case "ASK_GATE_NUMBER": return asksGateNumber
    case "ASK_DESTINATION", "REJECT_PLACE": return listsDestinations
    case "REJECT_GATE": return statesGateRange
    default: return false
    }
}

/// Scores one record. `previous` holds the scores of the earlier turns of the same conversation.
func score(_ record: SpokenClipRecord, previous: [SpokenClipScore]) -> SpokenClipScore {
    if record.needsMicrophone {
        return SpokenClipScore(status: "NOT RUN", message: "needs microphone")
    }
    let outcome = record.outcome
    // Rule: once a turn is wrong (including a wrong question), later turns are not run.
    if let earlier = previous.last(where: { $0.status != "NOT RUN" || $0.message.hasPrefix("needs LLM") }) {
        if earlier.status == "NOT RUN" {
            return SpokenClipScore(status: "NOT RUN", message: "earlier turn needs LLM")
        }
        if earlier.status == "FAIL" {
            let ran = outcome.result == "notRun" ? "" : " (replay continued anyway)"
            return SpokenClipScore(status: "NOT RUN", message: "earlier turn wrong\(ran)")
        }
    }
    let audioTested = !record.utteranceFromManifest
    let matched = turnMatchesExpected(outcome, kind: record.expectedKind, label: record.expectedLabel,
                                      gateID: record.expectedGateID)
    var result = SpokenClipScore(status: "")

    switch outcome.result {
    case "ready":
        result.actual = "ready \(outcome.label ?? "?")" + (outcome.gateID.map { " \($0)" } ?? "")
    case "clarify":
        result.actual = "clarify: \(outcome.message ?? "")"
    case "invalidResponse":
        result.actual = "invalidResponse"
    case "emptyTranscript":
        result.actual = "empty transcript"
    case "error":
        result.actual = "error: \(outcome.error ?? "")"
    default:
        result.actual = ""
    }

    switch outcome.result {
    case "notRun":
        return SpokenClipScore(status: "NOT RUN", message: "earlier turn wrong")
    case "needsLLM":
        return SpokenClipScore(status: "NOT RUN", message: "needs LLM (parser did not decide)")
    default:
        break
    }

    let sameWords = spokenWords(record.utterance ?? "") == spokenWords(audibleWords(of: record.text))
    if matched, outcome.result == "clarify" {
        if isGoodQuestion(outcome.message ?? "", for: record.rubricLabel) {
            result.status = audioTested ? "PASS" : "TEXT ONLY"
            result.message = "GOOD question"
        } else {
            result.status = "FAIL"
            // A wrong question about misheard words starts with the recognition error.
            result.stage = audioTested && !sameWords ? "speech recognition" : "wrong question"
            result.message = "WRONG QUESTION: expected \(record.rubricLabel)"
        }
        return result
    }
    if matched {
        result.status = audioTested ? "PASS" : "TEXT ONLY"
        return result
    }

    result.status = "FAIL"
    // A failure on recognized audio that passes on the audible manifest text is a recognition error,
    // unless the recognized words are the manifest's words and only punctuation differs.
    let replayPassed = record.textReplay.map {
        turnMatchesExpected($0, kind: record.expectedKind, label: record.expectedLabel, gateID: record.expectedGateID)
    } ?? false
    if audioTested, replayPassed, !sameWords {
        result.stage = "speech recognition"
    } else if audioTested, replayPassed {
        result.stage = "LLM decision"
        result.message = "correct with the manifest's punctuation; "
    } else {
        switch outcome.result {
        case "emptyTranscript": result.stage = "speech recognition"
        case "invalidResponse": result.stage = "reply format"
        case "error": result.stage = "error"
        default: result.stage = outcome.decidedBy == "parser" ? "parser" : "LLM decision"
        }
    }
    if outcome.result == "ready" {
        result.message = "WRONG ACCEPT: searched for \(result.actual.dropFirst("ready ".count)) "
            + "instead of \(record.rubricLabel); " + result.message
    }
    if outcome.result == "invalidResponse", outcome.rawReply?.trimmingCharacters(in: .whitespacesAndNewlines)
        .hasSuffix("}.") == true {
        result.message += "reply ends with \"}.\""
    }
    result.message = result.message.trimmingCharacters(in: CharacterSet(charactersIn: "; "))
    return result
}

private func writeRecords(_ records: [SpokenClipRecord], name: String) throws -> URL {
    let directory = SpokenClipEnvironment.resultsDirectory
    try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
    let url = directory.appending(path: "\(name).json")
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]
    try encoder.encode(records).write(to: url)
    return url
}

/// The app's MLX model cannot run on the Simulator: MLX needs a Metal GPU family the Simulator lacks
/// and aborts the process in `mlx::core::metal::Device::Device()`.
private var appModelRunsHere: Bool {
    #if targetEnvironment(simulator)
    false
    #else
    true
    #endif
}

/// Transcribes and replays every conversation of one voice, then writes `<voice>.json`.
private func runVoice(_ voice: String) async throws {
    let folder = try SpokenClip.folder
    let clips = try SpokenClip.load().filter { $0.voice == voice }
    #expect(!clips.isEmpty)

    let status = await requestSpeechAuthorization()
    try #require(status == .authorized, "Speech recognition authorization: \(status.rawValue)")
    let container = appModelRunsHere ? try await loadAppModel() : nil

    var records: [String: SpokenClipRecord] = [:]
    for clip in clips { records[clip.file] = SpokenClipRecord(clip) }

    // Entries sharing id + voice are one conversation, in turn order.
    let conversations = Dictionary(grouping: clips.filter { !$0.needsMicrophone }, by: \.id)
    for id in conversations.keys.sorted() {
        let turns = conversations[id, default: []].sorted { $0.turn < $1.turn }
        var utterances: [String] = []
        for clip in turns {
            do {
                let transcript = try await transcribe(folder.appending(path: clip.file))
                records[clip.file]?.transcript = transcript
                utterances.append(transcript)
            } catch where isNoSpeechError(error) {
                records[clip.file]?.transcript = ""
                utterances.append("")
            } catch {
                // Recognition is unavailable (as on the Simulator): use the words a listener can hear.
                records[clip.file]?.transcriptionError = String(describing: error)
                records[clip.file]?.utteranceFromManifest = true
                utterances.append(clip.audibleText)
            }
            records[clip.file]?.utterance = utterances.last
        }

        let outcomes = await replayConversation(turns: turns, utterances: utterances, container: container)
        for (clip, outcome) in zip(turns, outcomes) { records[clip.file]?.outcome = outcome }

        let usedAudio = turns.allSatisfy { records[$0.file]?.utteranceFromManifest == false }
        let failed = zip(turns, outcomes).contains { clip, outcome in
            !["notRun", "needsLLM"].contains(outcome.result)
                && !turnMatchesExpected(outcome, kind: clip.expected.kind, label: clip.expected.label,
                                        gateID: clip.expected.gateID)
        }
        if usedAudio && failed {
            let replay = await replayConversation(turns: turns, utterances: turns.map(\.audibleText),
                                                  container: container)
            for (clip, outcome) in zip(turns, replay) { records[clip.file]?.textReplay = outcome }
        }
    }

    let ordered = clips.compactMap { records[$0.file] }
    let url = try writeRecords(ordered, name: voice)
    print("Spoken clip records for \(voice): \(url.path(percentEncoded: false))")
}

private func csvField(_ value: String) -> String {
    let needsQuotes = value.contains(",") || value.contains("\"") || value.contains("\n")
    return needsQuotes ? "\"\(value.replacing("\"", with: "\"\""))\"" : value
}

/// Scores every manifest entry from the voice files written so far and writes results.csv.
private func writeReport() throws {
    let directory = SpokenClipEnvironment.resultsDirectory
    var records: [String: SpokenClipRecord] = [:]
    for voice in ["af_heart", "af_bella", "af_nicole"] {
        let url = directory.appending(path: "\(voice).json")
        guard FileManager.default.fileExists(atPath: url.path) else { continue }
        for record in try JSONDecoder().decode([SpokenClipRecord].self, from: Data(contentsOf: url)) {
            records[record.file] = record
        }
    }

    var rows = [["file", "voice", "caseID", "turn", "text", "transcript", "decided by", "raw LLM reply",
                 "expected", "actual", "status", "stage", "message"].joined(separator: ",")]
    var conversationSoFar: [String: [SpokenClipScore]] = [:]
    // Score turns in order so each turn sees its conversation's earlier scores.
    for clip in try SpokenClip.load().sorted(by: { ($0.voice, $0.id, $0.turn) < ($1.voice, $1.id, $1.turn) }) {
        let record = records[clip.file] ?? SpokenClipRecord(clip)
        let key = "\(clip.voice)/\(clip.id)"
        let result = records[clip.file] == nil && !clip.needsMicrophone
            ? SpokenClipScore(status: "NOT RUN", message: "voice not run yet")
            : score(record, previous: conversationSoFar[key, default: []])
        conversationSoFar[key, default: []].append(result)

        let transcript: String
        if record.utteranceFromManifest {
            transcript = "[manifest text, recognition failed] \(record.utterance ?? "")"
        } else {
            transcript = record.transcript ?? ""
        }
        let expected = switch clip.expected.kind {
        case "ready": "ready \(clip.expected.label ?? "?")" + (clip.expected.gateID.map { " \($0)" } ?? "")
        default: "\(clip.expected.kind) (\(clip.rubricLabel))"
        }
        rows.append([clip.file, clip.voice, clip.caseID, String(clip.turn), clip.text, transcript,
                     record.outcome.decidedBy ?? "", record.outcome.rawReply ?? "", expected, result.actual,
                     result.status, result.stage, result.message].map(csvField).joined(separator: ","))
    }
    try (rows.joined(separator: "\n") + "\n").write(to: directory.appending(path: "results.csv"),
                                                     atomically: true, encoding: .utf8)
}

// MARK: - Tests

@Suite(.enabled(if: SpokenClipEnvironment.enabled, "Set TEST_RUNNER_S2H_SPOKEN_CLIPS=1 to run the spoken clips"),
       .serialized)
struct SpokenQueryClipTests {
    @Test("Bundle contains the manifest and every clip")
    func bundledClips() throws {
        let folder = try SpokenClip.folder
        let clips = try SpokenClip.load()
        #expect(clips.count == 296)
        let missing = clips.filter { !FileManager.default.fileExists(atPath: folder.appending(path: $0.file).path) }
        #expect(missing.isEmpty, "Missing clips: \(missing.map(\.file))")
    }

    @Test("Probe: on-device speech recognition works on this device")
    func probe() async throws {
        let folder = try SpokenClip.folder
        let clips = try SpokenClip.load().filter { ["W1a", "G3a", "M1a"].contains($0.id) && $0.voice == "af_heart" }
        let directory = SpokenClipEnvironment.resultsDirectory
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        let reportURL = directory.appending(path: "probe.txt")
        var lines: [String] = []
        // Saved after every step so a crash or hang still leaves the earlier results.
        func log(_ line: String) throws {
            print("SPOKEN CLIP PROBE: \(line)")
            lines.append(line)
            try lines.joined(separator: "\n").write(to: reportURL, atomically: true, encoding: .utf8)
        }

        try log("speech authorization before request: \(SFSpeechRecognizer.authorizationStatus().rawValue) "
            + "(0 notDetermined, 1 denied, 2 restricted, 3 authorized)")
        let status = await requestSpeechAuthorization()
        let recognizer = SFSpeechRecognizer(locale: Locale(identifier: "en-US"))
        try log("speech authorization after request: \(status.rawValue)")
        try log("recognizer available: \(recognizer?.isAvailable ?? false), "
            + "supportsOnDeviceRecognition: \(recognizer?.supportsOnDeviceRecognition ?? false)")

        var utterances: [String] = []
        for clip in clips {
            do {
                let transcript = try await transcribe(folder.appending(path: clip.file))
                utterances.append(transcript)
                try log("\(clip.file) said \"\(clip.text)\" heard \"\(transcript)\" parser: \(parseQuery(transcript))")
            } catch {
                utterances.append(clip.audibleText)
                try log("\(clip.file) transcription error: \(String(reflecting: error))")
            }
        }

        guard appModelRunsHere else {
            try log("model not loaded: MLX aborts the process on the Simulator")
            return
        }
        do {
            let start = Date()
            let container = try await loadAppModel()
            try log("model loaded: \(await appModelID()) in \(Int(Date().timeIntervalSince(start))) s")
            for (clip, utterance) in zip(clips, utterances) {
                let session = ChatSession(
                    container,
                    instructions: appLLMInstructions,
                    generateParameters: GenerateParameters(maxTokens: 256, temperature: 0.0)
                )
                let reply = try await session.respond(to: utterance)
                await session.synchronize()
                try log("\(clip.file) LLM raw reply for \"\(utterance)\": \(reply)")
            }
        } catch {
            try log("model error: \(String(reflecting: error))")
        }
    }

    @Test("af_heart clips") func afHeart() async throws { try await runVoice("af_heart") }
    @Test("af_bella clips") func afBella() async throws { try await runVoice("af_bella") }
    @Test("af_nicole clips") func afNicole() async throws { try await runVoice("af_nicole") }

    @Test("Write results.csv from the voices run so far") func report() throws { try writeReport() }
}
