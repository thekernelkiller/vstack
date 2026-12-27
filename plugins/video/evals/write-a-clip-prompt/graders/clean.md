---
type: llm
weight: 2
---
PASS if the prompt says which image is the starting frame and that the other is a character reference for NOOR, gives each line its own time slot, leaves at least the last 2 seconds of the clip with nobody speaking (compare the end of the last spoken slot with the clip's duration), and says there are no subtitles or on-screen text. FAIL if any is missing. The 2 seconds is a house rule of the plugin: speech that runs closer to the end loses its last words.
