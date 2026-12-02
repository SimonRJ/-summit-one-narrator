"""Assemble and align the actual Voice C recordings without changing their speed."""

import argparse
import copy
from difflib import SequenceMatcher
import hashlib
import json
import re
import subprocess

import numpy as np
import soundfile as sf
from num2words import num2words

from synth import BUILD, IDS, MODEL_REVISION, RATE, ROOT, VOICE_SHA


PAUSES = {
    "T01.1": {3: 2.4, 7: 2.3, 9: 5.0},
    "T01.2": {3: 2.4, 6: 1.0, 9: 5.0},
    "T01.3": {3: 3.5, 8: 5.0},
    "T01.E": {1: 3.5, 6: 2.6, 8: 5.0},
    "T02.3": {3: 3.5, 8: 5.0},
    "T02.E": {1: 3.5, 6: 5.0},
    "T03.1": {3: 3.5, 8: 5.0},
    "T03.2": {3: 3.5, 7: 5.0},
    "T03.3": {3: 3.5, 7: 5.0},
    "T03.E": {1: 3.5, 6: 5.0},
    "T04.1": {3: 3.5, 7: 5.0},
    "T04.2": {3: 3.5, 7: 5.0},
    "T04.3": {3: 3.5, 8: 5.0},
    "T04.E": {1: 3.5, 6: 5.0},
}
SPOKEN_FORMS = {
    "centimetre": "centimeter",
    "centimetres": "centimeters",
    "metre": "meter",
    "metres": "meters",
    "cm": "centimeters",
    "m": "meters",
    "it's": "its",
    "cue": "queue",
    "headcount": "head count",
    "endpoints": "end points",
    "reread": "re read",
    "o'clock": "o clock",
    "oh": "o",
    "ex": "x",
    "factorisation": "factorization",
    "factorise": "factorize",
    "factorises": "factorizes",
    "colour": "color",
    "colours": "colors",
    "colouring": "coloring",
    "centre": "center",
    "centres": "centers",
    "neighbour": "neighbor",
    "neighbours": "neighbors",
    "neighbouring": "neighboring",
    "leftover": "left over",
    "kilogram": "kilograms",
    "kg": "kilograms",
    "nought": "zero",
    "weigh": "way",
    "weighs": "ways",
    "route": "root",
    "routes": "roots",
    "along": "a long",
    "nonzero": "non zero",
    # S033 proper-name homophones. These map recognition spellings back to the
    # written gallery names without changing the saved Voice C performance.
    "prue": "pru",
    "prues": "pru's",
    "raffi": "rafi",
    "raffi's": "rafi's",
    "cellar": "sela",
    "seller": "sela",
    "seller's": "sela's",
    "tomar": "toma",
    "rue": "row",
}


def clock_words(match):
    hour, minute = map(int, match.groups())
    if minute == 0:
        return f"{hour} o'clock"
    if minute < 10:
        return f"{hour} oh {minute}"
    return f"{hour} {minute}"


def fraction_words(match):
    numerator, denominator = map(int, match.groups())
    if denominator < 2:
        return match.group()
    base = {2: "half", 4: "quarter"}.get(denominator, num2words(denominator, to="ordinal"))
    if numerator != 1:
        base = "halves" if denominator == 2 else base + "s"
    return f"{numerator} {base}"


def tokens(text):
    text = text.lower().replace("’", "'")
    text = re.sub(r"\$(\d+(?:,\d{3})*)", r"\1 dollars", text)
    text = re.sub(r"(?<!\d)(\d{1,2}):([0-5]\d)(?!\d)", clock_words, text)
    text = re.sub(r"\b([1-9]\d*)\.5\b", r"\1 and a half", text)
    text = re.sub(r"\b(\d+)\.(\d+)\b", lambda m: f"{m[1]} point {' '.join(m[2])}", text)
    text = re.sub(r"\b(\d+)\s*/\s*(\d+)\b", fraction_words, text)
    text = re.sub(r"\b40s\b", "forties", text)
    text = re.sub(r"(?<=\d)\s*[×x*]\s*(?=\d)", " times ", text)
    text = text.replace("×", " times ").replace("÷", " divided by ").replace("+", " plus ")
    text = text.replace("=", " equals ").replace("−", " minus ")
    parts = re.findall(r"[a-z]+(?:'[a-z]+)?|\d+(?:,\d{3})*(?:st|nd|rd|th)?s?", text)
    result = []
    for part in parts:
        if part[0].isdigit():
            plural = part.endswith("s")
            numeral = part[:-1] if plural else part
            ordinal = numeral[-2:] in ("st", "nd", "rd", "th")
            numeral = numeral[:-2] if ordinal else numeral
            expanded = num2words(int(numeral.replace(",", "")), to="ordinal" if ordinal else "cardinal")
            terms = re.findall("[a-z]+", expanded)
            if plural:
                terms[-1] += "s"
            result.extend(terms)
        else:
            result.extend(SPOKEN_FORMS.get(part, part).split())
    return result


def recognized_terms(words, index, expected=()):
    """Keep the time of each recognised word when Whisper splits a written number."""
    text = words[index].word.strip()
    previous = words[index - 1].word.strip() if index else ""
    following = words[index + 1].word.strip() if index + 1 < len(words) else ""
    written_digits = re.fullmatch(r"([A-Z]{1,6})([0-9]*)[.!?,;:]?", text)
    if written_digits and sum(map(len,written_digits.groups())) > 1:
        letters, digits = written_digits.groups()
        spelled = [*letters.lower(), *(num2words(int(digit)) for digit in digits)]
        if letters.lower() not in expected and all(term in expected for term in spelled):
            return spelled
    if text.lower() == "x" and previous.isdigit() and following.isdigit():
        return ["times"]
    decimal = re.fullmatch(r"\.(\d+)[,.;]?", text)
    if decimal and previous.isdigit():
        return ["point", *[num2words(int(digit)) for digit in decimal[1]]]
    tail = re.fullmatch(r"(\d+)[,.;]?", text)
    if tail and re.fullmatch(r"\.\d+,", previous):
        return [num2words(int(digit)) for digit in tail[1]]
    if previous.isdigit() and re.fullmatch(r",000ths?[,.]?", text):
        return ["thousandths"]
    return tokens(text)


def align(script, recognized, start, end):
    expected = script.split()
    target = [(token, k) for k, word in enumerate(expected) for token in tokens(word)]
    expected_terms = {term for term, _ in target}
    heard = []
    for word_index, word in enumerate(recognized):
        terms = recognized_terms(recognized, word_index, expected_terms)
        for index, term in enumerate(terms):
            span = (word.end - word.start) / len(terms)
            heard.append((term, start + word.start + index * span, start + word.start + (index + 1) * span))

    matched = [[] for _ in expected]
    compare = SequenceMatcher(None, [x[0] for x in target], [x[0] for x in heard], autojunk=False)
    for match in compare.get_matching_blocks():
        for offset in range(match.size):
            matched[target[match.a + offset][1]].append(heard[match.b + offset][1:])
    words = [
        {"text": text, "start": min(t[0] for t in pairs), "end": max(t[1] for t in pairs), "matched": True}
        if pairs else {"text": text, "matched": False}
        for text, pairs in zip(expected, matched)
    ]

    cursor = 0
    while cursor < len(words):
        if words[cursor]["matched"]:
            cursor += 1
            continue
        stop = cursor
        while stop < len(words) and not words[stop]["matched"]:
            stop += 1
        left = words[cursor - 1]["end"] if cursor else start
        right = words[stop]["start"] if stop < len(words) else end
        width = max(0.0, right - left) / (stop - cursor)
        for k in range(cursor, stop):
            words[k].update(start=left + (k - cursor) * width, end=left + (k - cursor + 1) * width)
        cursor = stop

    last = start
    for word in words:
        word["start"] = min(end, max(last, word["start"]))
        word["end"] = min(end, max(word["start"], word["end"]))
        last = word["end"]
    return words, round(compare.ratio() * 100, 2)


def caption_cues(words):
    groups = []
    sentence = []
    for word in words:
        sentence.append(word)
        if word["text"].endswith((".", "?", "!")):
            groups.extend(caption_phrases(sentence))
            sentence = []
    if sentence:
        groups.extend(caption_phrases(sentence))

    cues = []
    for i, group in enumerate(groups):
        start = group[0]["start"]
        end = group[-1]["end"] + 0.13
        if i + 1 < len(groups):
            end = min(end, groups[i + 1][0]["start"])
        if end - start >= 0.12:
            cues.append({"start": start, "end": end, "text": " ".join(w["text"] for w in group)})
    return cues


def caption_phrases(sentence):
    while len(" ".join(word["text"] for word in sentence)) > 56:
        length = 0
        end = 0
        for word in sentence:
            length += len(word["text"]) + (1 if end else 0)
            if length > 56:
                break
            end += 1
        # Leave a complete phrase at the end of a sentence and prefer a nearby clause break.
        end = max(1, min(end, len(sentence) - 3))
        for index in range(end, max(2, end - 3), -1):
            if sentence[index - 1]["text"].endswith((",", ":")):
                end = index
                break
        # A formatted numeral may span several authored words. Keep its full
        # spoken form in one cue, rather than moving e.g. the final 'four' of
        # 'three hundred and fifty four' into the next caption.
        def inside_number(index):
            if not 0 < index < len(sentence) or sentence[index-1]['text'].endswith((',', ':', ';')):
                return False
            return all(tokens(sentence[k]['text']) and set(tokens(sentence[k]['text'])) <= NUMBER_TERMS
                       for k in (index-1, index))
        safe_end = end
        while inside_number(safe_end):
            safe_end -= 1
        if safe_end:
            end = safe_end
        else:
            while inside_number(end):
                end += 1
        yield sentence[:end]
        sentence = sentence[end:]
    if sentence:
        yield sentence


def load_recording(lesson, index, text):
    stem = f"{lesson}-{index:02}"
    meta = json.loads((BUILD / f"{stem}.json").read_text())
    if meta["reference_sha256"] != VOICE_SHA or meta["model_revision"] != MODEL_REVISION:
        raise ValueError(f"{stem}: incorrect narrator reference")
    if not meta["natural_speed"] or meta["narration_sha256"] != hashlib.sha256(text.encode()).hexdigest():
        raise ValueError(f"{stem}: recording does not match the current script")
    waveform, rate = sf.read(BUILD / f"{stem}.wav", dtype="float32")
    if rate != RATE or waveform.ndim != 1 or abs(len(waveform) / rate - meta["duration_seconds"]) > 0.02:
        raise ValueError(f"{stem}: unexpected audio format or duration")
    return waveform


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def numeral_suppression_tokens(tokenizer):
    """Suppress lexical digits, keeping timestamp/control tokens available."""
    eot = tokenizer.token_to_id('<|endoftext|>')
    if eot is None:
        raise ValueError('Recognizer has no end-of-text token')
    return [-1, *sorted(index for text, index in tokenizer.get_vocab().items()
                       if index < eot and re.search(r'[0-9]', text))]


def transcribe(model, waveform, *, use_vad=False, number_words=False):
    options = ({'suppress_tokens': numeral_suppression_tokens(model.hf_tokenizer)}
               if number_words else {})
    decoded, _ = model.transcribe(
        waveform[::3],
        word_timestamps=True,
        beam_size=5,
        condition_on_previous_text=False,
        language="en",
        vad_filter=use_vad,
        **options,
    )
    return [word for segment in decoded for word in segment.words or []]


NUMBER_TERMS = frozenset(('zero one two three four five six seven eight nine ten eleven twelve '
    'thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty '
    'sixty seventy eighty ninety hundred thousand million billion trillion and minus negative point').split())


def collapsed_numeral_groups(words, recognized, start):
    """Find matched zero-width number words backed by a zero-width ASR numeral."""
    anchors = [start + word.start for word in recognized
               if re.search(r'[0-9]', word.word) and abs(word.end - word.start) <= 1e-6]
    groups = []
    cursor = 0
    while cursor < len(words):
        first = cursor
        anchor = words[first]['start']
        while cursor < len(words):
            word = words[cursor]
            terms = tokens(word['text'])
            if not (word.get('matched') and terms and set(terms) <= NUMBER_TERMS
                    and abs(word['end'] - anchor) <= 1e-6 and abs(word['start'] - anchor) <= 1e-6):
                break
            cursor += 1
        if cursor > first:
            terms = [term for word in words[first:cursor] for term in tokens(word['text'])]
            if set(terms) - {'and', 'minus', 'negative', 'point'} and any(abs(anchor-t) <= 1e-6 for t in anchors):
                groups.append((first, cursor))
        else:
            cursor += 1
    return groups


def completely_matched_words(script, recognized):
    """Require every term of a compound number, not just e.g. 'forty' in 45."""
    target = [(term, index) for index, word in enumerate(script.split()) for term in tokens(word)]
    expected = {term for term, _ in target}
    heard = [term for index in range(len(recognized))
             for term in recognized_terms(recognized, index, expected)]
    matched = set()
    for block in SequenceMatcher(None, [term for term, _ in target], heard, autojunk=False).get_matching_blocks():
        matched.update(range(block.a, block.a + block.size))
    return {word for _, word in target
            if all(index in matched for index, (_, owner) in enumerate(target) if owner == word)}


def repair_measured_numeral_groups(script, words, alternate, start, end, primary_match, groups):
    """Apply reviewed numeral groups with measured timing and bounded neighbours.

    At most two adjoining words per side can join a repair when their old times
    overlap the measured numeral. Every replaced term must match exactly. Unsafe
    recognition fails closed instead of estimating a shift or requesting a retake.
    Explicit groups also support an archived positive numeral whose caption was
    evidenced to finish early; automatic preparation still selects only collapse.
    """
    if not groups:
        return words, []
    candidate, match = align(script, alternate, start, end)
    if match < max(90, primary_match - 3):
        raise ValueError(f'Word-form numeral recognition needs review: {match:.2f}%')
    exact = completely_matched_words(script, alternate)
    repaired = copy.deepcopy(words)
    reports = []
    for first, stop in groups:
        if not 0 <= first < stop <= len(words):
            raise ValueError('Numeral group is outside its script')
        terms = [term for word in words[first:stop] for term in tokens(word['text'])]
        if not terms or not set(terms) <= NUMBER_TERMS or not (
                set(terms) - {'and', 'minus', 'negative', 'point'}):
            raise ValueError('Measured group is not a numeral')
        old_start, old_end = words[first]['start'], words[stop-1]['end']
        if (candidate[first]['start'] > old_end + .02
                or candidate[stop-1]['end'] < old_start - .02):
            raise ValueError('Measured numeral does not span its original collapsed anchor or interval')
        left, right = first, stop
        while True:
            previous_end = repaired[left-1]['end'] if left else start
            following_start = repaired[right]['start'] if right < len(words) else end
            if candidate[left]['start'] < previous_end - 1e-6:
                if left == 0 or first-left >= 2:
                    raise ValueError('Numeral repair exceeds its left context bound')
                left -= 1
            elif candidate[right-1]['end'] > following_start + 1e-6:
                if right == len(words) or right-stop >= 2:
                    raise ValueError('Numeral repair exceeds its right context bound')
                right += 1
            else:
                break
        if any(index not in exact or candidate[index]['end'] <= candidate[index]['start']
               for index in range(left, right)):
            raise ValueError('Numeral repair has an unmatched term or collapsed measured word')
        if not start <= candidate[left]['start'] < candidate[right-1]['end'] <= end:
            raise ValueError('Numeral repair leaves its recorded scene')
        repaired[left:right] = copy.deepcopy(candidate[left:right])
        reports.append({'phrase': ' '.join(w['text'] for w in words[first:stop]),
            'original_start': old_start, 'original_end': old_end,
            'measured_start': candidate[first]['start'], 'measured_end': candidate[stop-1]['end'],
            'word_form_match_percent': match, 'replaced_word_indices': list(range(left, right)),
            'adjoining_words': [words[index]['text'] for index in range(left, right)
                                if not first <= index < stop]})
    if any(a['end'] > b['start'] + 1e-6 for a, b in zip(repaired, repaired[1:])):
        raise ValueError('Measured numeral repair overlaps another word')
    return repaired, reports


def repair_collapsed_numerals(script, recognized, words, alternate, start, end, primary_match):
    """Automatically select only zero-width numbers backed by original ASR digits."""
    groups = collapsed_numeral_groups(words, recognized, start)
    return repair_measured_numeral_groups(script, words, alternate, start, end, primary_match, groups)


def repair_numeral_timing(model, waveform, script, recognized, words, match, start, end):
    """One additional pass at most; no extra recognition for already timed scenes."""
    if not collapsed_numeral_groups(words, recognized, start):
        return words, []
    alternate = transcribe(model, waveform, number_words=True)
    return repair_collapsed_numerals(script, recognized, words, alternate, start, end, match)


def prepare(lesson):
    from faster_whisper import WhisperModel

    script = json.loads((ROOT / f"production/scripts/{lesson}.json").read_text())
    build = BUILD / lesson
    build.mkdir(parents=True, exist_ok=True)
    alignment_failure = build / "alignment-failure.json"
    alignment_failure.unlink(missing_ok=True)
    timing_failure = build / 'timing-failure.json'
    timing_failure.unlink(missing_ok=True)
    model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
    audio = [np.zeros(round(0.6 * RATE), dtype="float32")]
    cursor = len(audio[0])
    scenes = []
    captions = []
    for scene in script["scenes"]:
        index = scene["n"]
        waveform = load_recording(lesson, index, scene["narration"])
        start = cursor / RATE
        end = (cursor + len(waveform)) / RATE
        pause = PAUSES.get(lesson, {}).get(index, {"PUZZLE": 3.5, "RECAP": 5.0}.get(scene["stage"], 0.65))
        gap = np.zeros(round(pause * RATE), dtype="float32")
        spoken = transcribe(model, waveform)
        words, match = align(scene["narration"], spoken, start, end)
        if match < 80:
            # The decoder can invent words in quiet passages. A second pass
            # removes silence for recognition only and retains source timestamps.
            checked = transcribe(model, waveform, use_vad=True)
            checked_words, checked_match = align(scene["narration"], checked, start, end)
            if checked_match >= 97 and len(checked) > 1:
                spoken, words, match = checked, checked_words, checked_match
                print(f"{lesson} scene {index}: speech-only recognition {match:.2f}%", flush=True)
        try:
            words, numeral_repairs = repair_numeral_timing(
                model, waveform, scene['narration'], spoken, words, match, start, end)
        except ValueError as error:
            # Keep this separate from alignment-failure.json: the production
            # recorder must not generate a new take to solve a timestamp problem.
            timing_failure.write_text(json.dumps({'scene': index, 'reason': str(error),
                'source_recording_preserved': True}) + '\n')
            raise ValueError(f'{lesson} scene {index}: numeral timing needs review') from error
        print(f"{lesson} scene {index}: {match:.2f}% aligned, speech {start:.2f}–{end:.2f}s", flush=True)
        scenes.append({
            "n": index,
            "start": 0.0 if index == 1 else start,
            "end": end + len(gap) / RATE,
            "speech_end": end,
            "words": words,
            "recognized_speech": " ".join(word.word.strip() for word in spoken),
            "match_percent": match,
            **({'numeral_timing_repairs': numeral_repairs} if numeral_repairs else {}),
        })
        captions.extend(caption_cues(words))
        audio.extend([waveform, gap])
        cursor += len(waveform) + len(gap)

    average = sum(scene["match_percent"] for scene in scenes) / len(scenes)
    if average < 90 or min(scene["match_percent"] for scene in scenes) < 80:
        limit = 90 if average < 90 else 80
        alignment_failure.write_text(json.dumps({
            "scenes": [scene["n"] for scene in scenes if scene["match_percent"] < limit],
            "mean_match_percent": round(average, 2),
        }) + "\n")
        for scene in scenes:
            if scene["match_percent"] < 90:
                print(f"Review scene {scene['n']} ({scene['match_percent']:.2f}%): {scene['recognized_speech']}")
        raise ValueError(f"{lesson}: review the narration before publishing ({average:.2f}% mean alignment)")

    raw = build / "voice-c-raw.wav"
    sf.write(raw, np.concatenate(audio), RATE, subtype="PCM_24")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-18:TP=-2:LRA=9",
         "-ar", str(RATE), "-c:a", "pcm_s24le", str(build / "narration.wav")],
        check=True,
    )
    duration = cursor / RATE
    (build / "timeline.json").write_text(json.dumps({
        "id": lesson,
        "duration": duration,
        "narration_reference": VOICE_SHA,
        "model_revision": MODEL_REVISION,
        "mean_match_percent": round(average, 2),
        "scenes": scenes,
        "captions": captions,
    }, indent=2) + "\n")
    (build / "captions.vtt").write_text("WEBVTT\n\n" + "\n\n".join(
        f"{stamp(cue['start'])} --> {stamp(cue['end'])}\n{cue['text']}" for cue in captions
    ) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", choices=IDS)
    prepare(parser.parse_args().lesson)
