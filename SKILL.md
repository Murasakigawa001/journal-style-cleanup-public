---
name: journal-style-cleanup
description: Remove the traces that machine translation and AI drafting leave in a finished manuscript, without altering what it says or how it is organised. Trigger when the user says "I put this through a translator", "clean up the AI feel without touching the content", "no colons or dashes", "don't count first second third for me", "the paragraphs are fine, just make them read like a person wrote them", or asks for a final language pass on a text whose wording, numbers and structure must survive intact. Keeps whatever house style the user has stated and imposes none of its own. Not for drafting, cutting length to a limit (use a condensation skill), restructuring an argument, or checking references.
---

# Post-translation cleanup

The text already exists. Someone wrote it, or wrote it in another language and put it through a translator. The job is to remove what the machine added and nothing else.

Three failures are common and all three are worse than leaving the text alone.

The pass rewrites sentences that were fine, and the author no longer recognises their own argument. The pass applies a house style nobody asked for, so a semicolon that carried a real distinction disappears because some checklist called semicolons an AI tell. The pass improves the prose and quietly changes a number, a hedge, or the direction of a claim.

So the rule that governs everything below is minimal editing. Change a sentence only when you can name the trace it carries. Keep a log of what you changed and why, so the author can check that nothing else moved.

## 1. What the machine actually leaves behind

Machine translation and AI drafting leave different marks, and they need different treatment.

From translation, the usual residue is punctuation and rhythm transplanted from the source language. Full-width colons where the target uses a comma. Sentences of uniform length, because the source sentences were uniform. Every paragraph opening with the same connective. Nominalisations where the source had a verb. A literal rendering of a rhetorical question that reads as odd in the target.

From drafting, the residue is the statistical middle. Generic wording that stops at the category level. Claims of importance with no scope or source. Three-part lists built for rhythm. A closing paragraph that summarises and then gestures at the future. Headings that announce what the next paragraph will say.

Neither list is a defect in the argument. Both are surface. Fix the surface and leave the argument where it is.

## 2. House style is an input, not a default

Every convention in this document is subordinate to what the user has said and what the target venue requires. Ask before assuming, and when the two conflict, report the conflict instead of resolving it silently.

Some conventions are required by the genre and carry information. Parentheses around a sample size, a confidence interval, an abbreviation on first use, a file or variable code, a table or figure callout. Semicolons separating keywords or items inside a parenthetical list. An en dash in a numeric range. Removing these makes the text worse, and a request to "remove parentheses" or "remove semicolons" almost never means these.

Some conventions are stylistic and belong to the author. Whether the text uses the first person, whether paragraphs open with a topic sentence, whether headings are numbered, how long a paragraph runs. Do not normalise these. If the user writes short paragraphs, keep short paragraphs.

If the venue's requirements and the author's habits collide, say so in one sentence and follow the author's ruling on the text while noting what the venue expects.

## 3. The traces worth removing

Work through these in order. Each one names what to look at and what to do, without prescribing a rewrite.

Paragraph openers that carry no information. A sentence of fewer than about nine words whose only job is to announce the rest of the paragraph. Table callouts are the usual case, and the fix is to move the callout into a parenthesis on the sentence that carries the content, not to delete the reference.

Ordinal scaffolding. The first is, a second explanation, third, the third dimension. The writer counts on the reader's behalf and the reader has to hold the count. Replace the ordinal with the subject of the item, so the sentence begins with what it is about.

Metadiscourse. It is worth noting, the reasons are worth stating, this deserves comment, due to space limits. Delete, or replace with the content the phrase promises.

Dangling pronouns. A paragraph that begins with they, this or it whose referent sits two sentences back. Name the referent.

Repeated paraphrase. The same proposition in three consecutive sentences with different words. Keep the one carrying the most specific information.

Formulaic balance. Not only but also, on the one hand and on the other, while and while. One per section at most.

Transplanted punctuation. Colons introducing a list inside a sentence, dashes used where the target would take a comma, full-width marks in a Latin-script text, quotation marks of the wrong family.

Machine connectives. Moreover, furthermore, in addition at the head of consecutive paragraphs. A paragraph can usually start on its content.

Uniform sentence length. Three consecutive sentences within twenty per cent of each other in length reads as generated. Break one, or join two.

Noun stacks and passive piles. Nominalisations that hide the actor, three passives in a row. Convert one to a verb with a subject, and leave the rest.

## 4. What the pass may not touch

Numbers, units, ranges and percentages, including their sign and rounding.

Citations, reference numbering, and the order in which superscripts appear.

The direction of a claim and its degree of certainty. If the original says the interval crosses zero, the revision may not say the evidence is absent. If the original says compatible with two explanations, the revision may not pick one.

Hedges that the author put there deliberately. A single hedge is information. Two hedges in one sentence is where editing starts.

Section order, heading wording unless asked, table and figure placement.

Field terminology. A term that looks awkward may be the term the field uses. Uniform general vocabulary is itself a trace.

## 5. Procedure

Read the whole text once before editing anything, and note the author's habits, which are the baseline the revision must not drift from. Sentence length, opening pattern, punctuation, vocabulary register.

Mark candidate traces, then edit them one at a time. For each edit, record the sentence before, the sentence after, and the name of the trace. A short table with three columns is enough.

Rerun the audit and compare the two versions. The comparison reports what moved, not just what improved. Word count, sentence count, paragraph count, the count of numbers, the set of citation numbers.

Read the diff yourself. Any paragraph whose meaning shifted is a defect even if the prose is better.

## 6. Report

Deliver the cleaned file, the change log, and the audit output for both versions.

State which conventions you kept and why, especially the ones a checklist would have removed.

Do not describe the result as improved, tightened or polished. Say what was removed.

## 7. The audit script

```
python3 scripts/style_audit.py manuscript.docx
python3 scripts/style_audit.py old.docx --compare new.docx
```

The first form lists paragraph openers under nine words, ordinal scaffolding, metadiscourse, parentheses sorted by five kinds, semicolons in context, repeated three-word phrases and any stray characters outside the target script.

The second form reports the differences between two versions: word, sentence and paragraph counts, how many paragraphs changed, whether the set of numbers changed, and whether the set of citation numbers changed. A number that disappears or a citation that moves is a defect, not a style choice.

Neither form decides anything. Every flagged item is a candidate, and the decision stays with the author's stated conventions.
