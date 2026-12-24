# 🍳 Over Easy

**This is for the days when your brain has melted to the consistency of a sunny side up egg and can't make any more decisions... but your life still needs you to.**

Your AI reads all of it, then tells it to you like a picture book.

![Three pages of a story. Your car is sick, but only a little bit sick. Who should fix it? Bea it is.](example/over-easy.png)

It's a skill for Claude Code. Tell your AI you're fried. It does the reading and sorting, and a little story opens in your browser. There are one or two sentences on a page. Sometimes there are boxes, and you tap one. When you get to the end, your answers go back to your AI and it gets to work.

## Get it

```
npx skills add badm4ndy/over-easy
```

Or download this repo and put the `skills/over-easy` folder inside `~/.claude/skills/`.

It needs Python 3.8 or newer. There's nothing else to install.

## Use it

Say any of these:

- "Over easy: these three insurance quotes."
- "I'm fried. Walk me through my inbox."
- "I can't look at this contract. Over easy."

## Try a story without an AI

```
python3 skills/over-easy/build.py example/story.json
```

## What's in here

| File | What it does |
|---|---|
| `skills/over-easy/SKILL.md` | The instructions your AI follows |
| `skills/over-easy/build.py` | Opens the story and waits for your answers |
| `skills/over-easy/page.html` | How the story looks. Change the colours here |
| `example/` | A made-up story about a sick car |

The story runs on your own computer, and Over Easy doesn't send it anywhere else. Whatever your AI reads to write it goes to your AI company, same as always.

Free to use, change and share under the [MIT licence](LICENSE).

Its sister is [Teach Me Like I'm a Toddler](https://github.com/badm4ndy/teach-me-like-im-a-toddler), for when you want to understand something instead of decide it.

Made by Mandy LeBaron, also known as [BADM4NDY](https://badm4ndy.com).
