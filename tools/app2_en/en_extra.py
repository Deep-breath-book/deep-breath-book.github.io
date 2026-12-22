# -*- coding: utf-8 -*-
"""نوشته‌های جدای سایت انگلیسی: نام صندلی‌های جلد ۱، مثال‌ها و خاطره‌ها، دربارهٔ نویسنده، برچسب منبع‌ها. ترجمهٔ Sia Agent."""
import os, re
SEATS1 = {
 "c01": ["the pragmatist", "the self-assured", "the nature believer", "the nurture believer", "the mystic", "self-maker and traditionalist"],
 "c02": ["the outlook believer", "the positive thinker", "the law-of-attraction believer", "the introspector", "the believer in words", "the fatalist"],
 "c03": ["the rationalist", "the heart-follower", "the confident graduate", "the believer in his-and-hers minds"],
 "c04": ["the relativist", "the science believer", "the person of faith"],
 "c05": ["the get-to-the-pointer", "the one-true-meaning view", "the power watcher", "the perspective seer", "the common-definition view"],
 "c06": ["the proof seeker", "the eyewitness", "number lover, number hater", "the fallacy spotter"],
 "c07": ["the everybody-says-so view", "the video believer", "the statistics believer"],
 "c08": ["the self-taught researcher", "the expert believer", "the expert skeptic"],
 "c09": ["the responsibility view", "the circumstances view", "the not-my-fault view", "the problem solver"],
 "c10": ["the debate avoider", "the skeptic", "the listener", "the undoubting"]}
E = lambda t, x, s="": dict(t=t, x=x, s=s)
EXTRA = {
 "c01": [E("The bees", "When our own Sia had just learned to walk, he stuck his finger into the beehive in the yard every single day. He got stung, ran to his mother for a kiss, and went back the next day. Until his father took the hive away. Now he says, “I don't look at pain as an enemy. I look at it as a teacher.” He says only the bees have changed. Some of them are people, some are circumstances, and some are his own hard decisions. Which of your bees are you running from, even though you know it taught you something?")],
 "c02": [E("Another study by the same psychologist", "In another study by the same psychologist, women who pictured their weight loss more optimistically lost less weight.", "Oettingen, “Rethinking Positive Thinking”, 2014; a small study of 25 women")],
 "c07": [
  E("A study about searching the internet", "The narrator found a study that had tested exactly this. People were asked whether some recent news stories were true. Some of them were told to search online before answering. You would expect the search to help. But the people who had searched believed the false stories about one-fifth more often.", "Aslett et al., 2024, Nature"),
  E("Links shared without being opened", "Researchers looked at more than thirty-five million Facebook posts that contained a link. About three-quarters of those links had been shared by someone who had not opened them.", "Sundar et al., 2024, Nature Human Behaviour (PubMed 39562798)"),
  E("George Floyd: sometimes a video saves the truth", "When George Floyd died in the United States, the first police statement said a man had died after a medical incident. A few hours later, a video taken on a phone by a seventeen-year-old girl went out, and a police officer's knee was on his neck. Without that video, the statement might have stood.", "First statement of the Minneapolis police, May 2020"),
  E("The Kuwaiti girl: the video was untouched, the problem was in the words", "Before the Gulf War, a fifteen-year-old girl wept in front of members of the US Congress and said she had seen with her own eyes how Iraqi soldiers in Kuwait took newborns out of incubators and left them to die. Millions of people saw the film. Later it turned out that she was the daughter of Kuwait's ambassador to the United States, and that a public relations firm working for Kuwait had a hand in arranging that session. Reporters who went to Kuwait's hospitals after the war found no evidence for the story. Other crimes of that occupation are recorded separately. That is the worst harm a false testimony does: afterward, every true testimony gets beaten with it.", "The Nayirah testimony, 1990"),
  E("The war game", "The makers of that game have themselves written a guide on how to tell its images from real war.", "Arma 3, Bohemia Interactive, 2022"),
  E("The number of steps in one study", "In one study, older women who walked about 4,400 steps a day died far less often than the least active, and the benefit leveled off at around 7,500 steps.", "Lee et al., 2019, JAMA Internal Medicine")],
 "c08": [
  E("A sentence people send around as the Buddha's", "There is another sentence that gets sent around a lot in this debate, signed “Buddha”: trust no words, not even mine, unless they agree with your own reason. Open the old Buddhist text and half of it is there. It says don't accept something only because it is a custom, or because it is written, or because your teacher said it. But the same list also says don't accept it only because it agrees with your own reasoning or your own view. Then it says: look at whether it leads to good or to suffering, and at what the wise say about it. Remember the half sentence? Here is one more.", "Kesamutti (Kalama) Sutta"),
  E("Another Nobel winner", "Kary Mullis won a Nobel Prize for a method that every laboratory uses today. The same man did not accept that the HIV virus causes AIDS.", "Kary Mullis, Nobel Prize in Chemistry 1993"),
  E("Following", "One day our own Sia wanted to become a cleric, so that he wouldn't have to follow anyone. He read the religious books, and only then found out what was in them. Now he claims that anyone who reads the whole Quran and understands it won't stay a Muslim. Of course, many people have read all of it and stayed Muslim. They say Sia is the one who didn't understand.")],
 "c09": [E("The motorcycle", "Our own Sia rides his motorcycle so fast that I won't tell you the number. He has arrived safely every time, and he says it's skill. Maybe he's just been lucky.")],
 "c10": [E("Another debate", "In another debate, about marriage, a woman said that until she read up for that very program, she had believed something false about divorce.")]}
ABOUT = """I am not a philosopher, not a scientist, not a university professor. I'm a person who asks a lot of questions and doesn't get along easily with ready-made answers.

The idea for this series came from something simple. Many times I saw two people look at the same event and see two completely different things. Both are sure, both have reasons, and neither hears the other. Many times I have been one of those two people myself.

I asked myself why there are so few places where both sides sit next to each other, each with its strongest argument, and someone in the middle asks “How do you know?” without wanting to make fun of either. I wanted to build such a place.

I don't look at the world neutrally. Nobody does. I don't believe in God, and I have my own opinions about politics and about women and men. I say this so that you know, and if somewhere you see that my side of the scale has gotten heavier, you have every right to use the tools you read about in this book and ask me too: where is your evidence?

A few things matter to me. That we don't accept something only because we have heard it since childhood. That we criticize a thought without making the person who holds it small. That the effect of what we do on other people's lives matters more than the name we give our belief. And that hard things can be said in plain words. Someone who has no time or patience for heavy books still has the right to understand.

The book I love most in my life is “The Little Prince”, in Ahmad Shamlou's Persian translation. I didn't find a soul in the English version; to me, Shamlou gave it that soul. I love the fox most of all, when it talks about taming. From the fox I learned that the worth of anything is the life you have spent on it.

If you disagree with me after reading this book, I won't be upset. If you know why you disagree, and can state my view in a way that I myself would accept, the book has done its work.

Before you accept my words too, take a deep breath."""
HAND = {}
WHOLE = {"UNODC": "No definition of terrorism is accepted by everyone: UN Office on Drugs and Crime (UNODC)", "IPCC": "The human footprint in the air: IPCC Sixth Assessment Report"}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src_labels.txt"), encoding="utf-8"):
    if "|" in l: k, t = l.rstrip("\n").split("|", 1); HAND[k] = t
DIG = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
def latin(l):
    l = l.translate(DIG)
    for a, b in ((" و همکاران", " et al."), ("«", "“"), ("»", "”"), ("،", ","), ("؛", ";"), (" و ", " and "), (" تا ", " to ")): l = l.replace(a, b)
    l = re.sub(r"“[^”A-Za-z]*”", " ", l)
    l = re.sub(r"[\u0600-\u06FF\u200c]+", " ", l)
    l = re.sub(r"\(\s*[,;:. ]*\)", " ", l)
    l = re.sub(r"^\s*(?:and|to|[\s:;,.·()/\d])+(?=[^\d\s])", "", l) if not re.match(r"\s*\d{4}", l) else l
    l = re.sub(r"\s+([,;:.)”])", r"\1", l); l = re.sub(r"([(“])\s+", r"\1", l)
    for _ in range(4): l = re.sub(r"([,;:·])\s*(?=[,;:·])", "", l); l = re.sub(r"\b(and|to)\s*(?=[,;:.)]|$|and\b|to\b)", "", l)
    l = re.sub(r"\s{2,}", " ", l).strip(" ,;:.·/-")
    parts = re.split(r"(“[^”]*”)", l); l = "".join(x if x.startswith("“") else re.sub(r":\s", "; ", x) for x in parts)
    l = "; ".join(x for i, x in enumerate(re.split(r";\s*", l)) if i == 0 or re.search(r"[A-Za-z]{3}", x)).replace(";;", ";")
    if l.count("(") != l.count(")"): l = l.replace("(", "").replace(")", "")
    return re.sub(r"\s{2,}", " ", l).strip(" ,;:·")
def sources(S):
    return {v: {c: [[HAND.get(f"{v}.{c}.{i}") or WHOLE.get(latin(l)) or latin(l), u] for i, (l, u) in enumerate(L)] for c, L in C.items()} for v, C in S.items()}
