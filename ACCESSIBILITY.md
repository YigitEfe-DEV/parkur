# Accessibility

Parkur aims to meet WCAG 2.2 level AA. If something gets in your way, [open an issue](https://github.com/mstfbiccer/parkur/issues/new/choose). We treat it as a bug.

## What is checked

`tests/a11y.py` opens every screen in English and Turkish, at 1280 and 320 pixels wide, and runs on every pull request. It checks:

- the WCAG 2.0, 2.1 and 2.2 A and AA rules of axe-core, plus the stricter AAA text contrast (7:1)
- a whole race done with the keyboard alone, including where the focus goes after each step
- that the end of a race is announced to screen readers
- that buttons and links are at least 24 by 24 pixels. The steps in a lane are narrower; the results table opens the same answers
- that nothing breaks with wider text spacing, and that pages do not scroll sideways at 320 pixels

## What is not checked yet

Automated rules find only part of the problems. Parkur has **not** yet been tested by people who use a screen reader every day, and we have not done a full pass with VoiceOver, NVDA or JAWS. If you use one of these, your report would help more than any tool.

Model answers are shown as the model wrote them. Their language is marked only in races, because in a chat we cannot know it.

## Good to know

- **Race lanes:** Tab takes you to a lane, the left and right arrows move between answers, and Enter opens one.
- **Chat:** Enter sends, Shift and Enter starts a new line.
- The illustration moves for less than five seconds, and not at all if your system asks for reduced motion.
- Colour is never the only sign. Wrong answers are outlined, errors are striped, and each has a text label.
