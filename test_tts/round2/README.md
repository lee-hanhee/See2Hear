# Round 2 test clips

| File | What it is |
|---|---|
| `rubric.md` | What the app should do for each kind of request |
| `queries.csv` | 100 rows (98 spoken, 2 silence or noise only), each tied to a rubric case |
| `render.py` | Speech, speed, pauses, noise and masked words |
| `generate_audio.py` | Runs everything on Modal and writes `clips/` |

Generate from the repo root: `modal run test_tts/round2/generate_audio.py`

Voices: `af_heart`, `af_bella` and `af_nicole`, the best-graded US voices in
[Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M). The background noise is synthetic
pink noise, not a recording of an airport.

## Using the clips in Xcode

1. Drag `clips` into the project, choose **Create folder references** (blue folder), and
   tick only the **See2HearTests** target. This keeps the clips out of the app.
2. Load the manifest in a test:

```swift
import Foundation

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

    static func load(from folder: URL) throws -> [SpokenClip] {
        try JSONDecoder().decode([SpokenClip].self, from: Data(contentsOf: folder.appending(path: "manifest.json")))
    }
}
```

In a Swift Testing suite the folder is `Bundle(for: SomeTestClass.self).url(forResource: "clips", withExtension: nil)`.

- **File tests:** pass a clip to `SFSpeechURLRecognitionRequest`, then use the transcript as
  the `capture` result of `resolveQueryConversation`. Rows that share an `id` and `voice` are one
  conversation, in `turn` order.
- **`needsMicrophone` clips** test the listening timers, so play them aloud to the app on a phone.
- `expected.kind` cannot tell one `clarify` from another. Check the reply against `rubricLabel`.
