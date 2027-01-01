# "He sold a bank an airport that didn't exist" Short (invisible airport)
Style V1.2 (Arghya's card, 2027-01-01). Script and visual plan are Arghya's own: followed as written, no script change, no fact check. Voice: Michael (voiceover-maker), 42.01 s. Video 43.65 s + 0.5 s thumbnail.
Skin tones come from the plan's CHARACTERS list (not the default tone): conman warm dark brown, director light tan, buyers light olive, owners fair, detectives mixed.

| shot | time (s) | voice | picture | built in |
|---|---|---|---|---|
| S1 | 0.00-2.75 | He sold a bank an airport that didn't exist. | a normal airport on its grass plot in the middle of a busy city (Arghya's corrections: not golden, no tray, not alone on a meadow), radar turning, plane taking off; flickers off twice (1.48, 1.76), pops away at 2.05 ("exist") and leaves waving grass. Title AIRPORT FOR SALE? | airfield.py |
| S2 | 2.75-5.00 | And the bank kept paying for years. | sunny loading bay, $ sacks ride out of the open door, calendar flips 1995 to 1998 | airbank.py |
| S3 | 5.00-9.23 | His trick? ... boss of Nigeria's central bank. | real mirror: he pins on the badge GOVERNOR, CENTRAL BANK (5.6), straightens the tie, sly smile | airoffice.py |
| S4 | 9.23-15.00 | Then he promised a Brazilian bank director ... | Sao Paulo office: blueprints unroll, gift box slides over, lid pops (12.2 "ten million") $10,000,000, director's glasses fog up | airoffice.py |
| S5 | 15.00-18.45 | The payments reached ... | giant money counter, digits race, lock on $242,000,000 (17.3). Title $242 MILLION | airbank.py |
| S6 | 18.45-22.15 | Nobody noticed, until a Spanish bank ... | bank steps, three buyers walk in slow motion, silver case BUYING | airbank.py |
| S7 | 22.15-24.10 | At a meeting, one man asked: | glossy table mirrors the windows; silence; the questioner raises his hand (22.6-23.4), all look at him | airoffice.py |
| S8a | 24.10-25.30 | "Why is half your bank's capital | map on the boardroom screen zooms from Brazil to the Caribbean | airoffice.py |
| S8b | 25.30-27.65 | sitting in the Cayman Islands?" | down to a small island, huge pile of money alone on the sand. Title CAYMAN ISLANDS? | airisland.py |
| S9 | 27.65-31.55 | Five countries investigated, and the conman went to prison. | courtyard: five detectives run in from five sides, cage drops with a clang (30.70), badge falls and bounces (31.14) | airjail.py |
| S10 | 31.55-34.10 | But who paid for the invisible airport? | slow drone flight, empty field with the same city behind it, one windsock | airfield.py |
| S11 | 34.10-39.05 | The bank's own owners! ... | vault: owners tip their own safes, cash pours on the glossy table, buyers nod, owners wipe their foreheads (37.1) | airoffice.py |
| S12 | 39.05-43.65 | So, what would you name an airport ... | blank airport sign, clear sky. Title WHAT WOULD YOU NAME IT? | airfield.py |

## Logic check
- S3: a real mirror would show the badge text backwards; it is shown readable on purpose.
- S10: no old runway, although the reference photo has one: the airport never existed.
- S6: the door behind the buyers is closed, they walk along the steps toward the camera side.
- S9: the cage hangs over the courtyard from the start (its shadow is on the wall), so it does not come from nowhere.
- All shots daytime; no character passes through furniture; cash in S11 falls with real physics.
## Render
`python3 -I tools/air_fetch.py` (CC0 Poly Haven), `npm pack world-atlas` unpacked to $ATLAS (Natural Earth, public domain), `python airtrees.py`, then `bash tools/air_seq.sh <ABS dir>`, `python tools/air_post.py <dir>`, `bash tools/air_assemble.sh <out>`.
