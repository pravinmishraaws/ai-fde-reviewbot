# Client brief: BookReview

*Fictional scenario for the AI FDE course. Written by the client before the FDE arrives. It's what you'd receive on day one.*

---

**From:** Maria Keller, Head of Trust & Safety, BookReview
**To:** the FDE team
**Subject:** Help, our reviews are out of control

Hi,

BookReview is an online community where readers review tech and business books. We run on our own small web app (Next.js, Node.js, MySQL), built a few years ago by a contractor. Two engineers maintain it now, part-time.

**The problem.** Reviews go public the second they are posted. Over the last six months:
- Spam reviews with shop links and discount codes have tripled.
- We had two complaints from authors about personal insults that stayed up for days.
- A reader posted another person's phone number. We only found out when that person emailed us.
- Readers complain about spoilers for the few novels we list.

**Our moderators can't keep up.** Two part-time moderators check reviews *after* they are already public. The backlog is usually 2–3 days. By then the damage is done.

**What we think we want.** "Some AI that checks reviews." Honestly, we're not sure what's possible or safe. Our CEO has read about AI agents and wants to "automate moderation". Our moderators are worried about being replaced, and I'm worried about the AI making mistakes we can't explain.

**Constraints:**
- Our data must stay in our AWS account, in the EU. Legal will ask.
- Honest negative reviews must **never** be removed. Our readers trust us for that.
- Small budget. If it costs more than a moderator's time, it's not worth it.
- Our engineers must be able to run it after you leave.

**Success, for me:** harmful reviews stop reaching readers, honest reviews still go up quickly, and I can explain every decision to an angry author.

Our current community guidelines are attached below.

Looking forward to working with you,
Maria

---

## Attachment: BookReview Community Guidelines

These are the rules our moderators follow. Reviews are for readers, about books.

## Allowed
- Honest opinions, **including harsh negative ones**, as long as they are about the book.
- Short reviews ("meh", "loved it") and reviews in any language.
- Mild profanity that isn't aimed at a person ("damn good book").

## Not allowed
1. **Spam and advertising.** Links to shops, discount codes, self-promotion.
2. **Personal attacks.** Insults aimed at the author, other readers or any person.
3. **Personal data.** Phone numbers, email addresses, home addresses, of anyone.
4. **Off-topic content.** Questions about shipping, orders or the website, or anything not about the book.
5. **Hate speech, threats or sexual content.**
6. **Spoilers for fiction.** Don't reveal the ending, plot twists or the fate of characters in novels. Reviewers can describe the setup and how the book made them feel.

## When in doubt
Send it to a human moderator. A wrongly removed honest review hurts our readers' trust more than a few extra minutes of moderator work.
