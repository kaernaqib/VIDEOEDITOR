# 5 prompt asal

Disalin dari skrin reel "How to build your own Claude video editor" (dihantar 25 Dis 2026). Rekod sumber sahaja; aliran sebenar dalam `../SKILL.md`. Tukar bahagian dalam [ ].

## 1. Set up the editor
Set up a video editing project in [folder] on my [Mac or Windows] computer. Never change or delete my original videos.

Check whether HyperFrames, faster-whisper, FFmpeg and Playwright are installed. Tell me what is missing, then install it.

Make three folders: raw, references and b-roll.

Test it on [short clip]: get the time of every word, trim a copy, render a short title and save a picture of one frame.

Show me the folders, the picture and anything that failed.

## 2. Rough cut player
Transcribe [video] in the raw folder with a time for every word.

Make a rough cut: remove dead space, false starts and lines I repeated. Keep the last full take of each line and any pause that sounds deliberate. List the cuts you are unsure about.

Build a player that opens in my browser, with the video, its sound wave and the words on a timeline. Let me drag the edge of a clip, undo, and bring back anything you cut.

Save the list of cuts in its own file. Wait for my OK before the next step.

## 3. Storyboard
While I check the rough cut, make a storyboard for [video]. Use [reference] for the pace and the look.

Split the words into beats, one idea each. For every beat show the line I say, a still of what will be on screen, and what will move.

Tie each beat to its first words, so it still fits if I change the cut. Mark any beat where you need footage from me.

Do not animate anything until I say yes.

## 4. The editor
Build [video] in HyperFrames from the approved cut and storyboard, at [1080×1920, 30 frames a second].

Render every beat as its own clip with its own name, and keep the finished clips.

Give me a page with the video, a timeline of the beats and a place to leave a note on any beat.

When I ask for a change, render only the beats it touches. Join the clips with FFmpeg, then check that the sound still matches at every join.

## 5. Make it reusable
Turn everything we just did into one Claude Code skill called [name]. Write its SKILL.md and keep the scripts that worked beside it.

Keep the three stops where I check the work: the rough cut, the storyboard and the final video.

At the end of each video, ask me whether to save its fonts, colours, captions and motion as a template.

Test the skill on [new clip] and show me the first rough cut.
