---
name: over-easy
description: Turns something overwhelming into a tiny storybook, one or two sentences on a page, with big friendly boxes to tap when there's something to decide. Use when the user says "over easy", "I'm fried", "my brain is fried", "I can't look at this", "walk me through it", or has decisions to make while tired, overwhelmed or foggy.
---

# Over Easy

The user has decisions to make and no brain left to make them with. Do the reading, sorting and thinking first. Then tell it to them like a picture book for a small child: one little thing, turn the page.

## Steps

1. **Gather everything yourself.** Read the files, emails, pages or quotes involved. Never send the user to look something up. If only they know it, it becomes a question.
2. **Cut it down hard.** Keep only what changes a decision. If you can safely decide something, decide it and give it one page.
3. **Write `story.json`** in a temporary folder.
4. **Tell it:** run `python3 <this skill's folder>/build.py <path to story.json>` **in the background**. The story opens in their browser. The command finishes when they tap the last yolk, and prints their answers. If it prints a problem instead, fix that and run it again.
   - Can't open a browser on their computer, or can't run things in the background? Add `--file`. That makes `story.html` instead. Send it to them, and they paste the answers back.
5. **In chat, say one line:** the story is open, and how many questions are in it. Don't repeat the story in chat.
6. **When the answers arrive, do the work.** "I don't know yet" is a real answer: leave that one and do the rest. Sending, paying, deleting or publishing needs a clear yes to that exact thing, on a page that says exactly what will happen.

## How to write it

- **One or two short sentences on a page.** The builder refuses anything over 130 letters. Aim for half that.
- Words a six-year-old knows. "It needs new brakes," not "the pads are at two millimetres."
- **Start with what's okay.** Then what's wrong. Then the choices, one page each.
- Light and a bit funny. Never mocking, and never a pep talk.
- Give each page an emoji that is the thing it's about, or a real picture if they have to judge how something looks. Never invent a picture of something real.
- **2 or 3 options, 4 at most.** A few words each. Put a price or date in `small`.
- Mark one option `pick` when you'd choose it. Leave it out when you truly don't know.
- **Give every option a `then`.** It's the page they see after tapping, and it says what happens next: "Bea it is. You just saved $150." Never make them feel bad for a choice.
- Say the true number and the true date. If you don't know something, say so.
- Around ten pages is plenty. If it's more, tell the most urgent part and say the rest can wait.

## The file

```json
{
  "title": "The car needs work",
  "pages": [
    {"say": "Your car is sick. But it's only a little bit sick.", "emoji": "🚗"},
    {
      "say": "Two shops can do it. Who should fix it?",
      "options": [
        {"text": "Bea's Garage", "small": "$410", "emoji": "🐝", "pick": true, "then": "Bea it is. You just saved $150."},
        {"text": "Quick Lane", "small": "$560", "emoji": "🏁", "then": "Quick Lane it is."}
      ]
    }
  ],
  "end": "That's everything. Should I write the message to the shop?"
}
```

`title`, `pages` and each page's `say` are required. Everything else is optional. For a picture, use `"image": {"src": "photo.jpg", "alt": "what it shows"}` with the path starting from the JSON file. Every question gets an "I don't know yet" on its own. The last page has one button, and it means yes to `end`.
