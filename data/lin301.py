import os
import re
import pandas as pd
import unicodedata
from nltk.corpus import wordnet as wn
import spacy
nlp_it = spacy.load("it_core_news_sm")

HERE = os.path.dirname(__file__)   # the folder lin301.py lives in: data/

def ttr(words):
    return len(set(words)) / len(words)

def ttr_first(words, n=10000):
    return len(set(words[:n])) / len(words[:n])

def avg_word_len(words):
    total = 0
    for w in words:
        total += len(w)
    return total / len(words)

def ly_rate(words):
    count = 0
    for w in words:
        if w.endswith("ly"):
            count += 1
    return count / len(words) * 1000

def stopword_rate(words, stopwords):
    count = 0
    for w in words:
        if w in stopwords:
            count += 1
    return count / len(words)

def load_text(filename):
    with open(os.path.join(HERE, "gutenberg", filename), "r", encoding="utf-8") as f:
        lines = f.readlines()
    while not lines[0].startswith("*** START"):
        lines = lines[1:]
    lines = lines[1:]
    while not lines[-1].startswith("*** END"):
        lines = lines[:-1]
    lines = lines[:-1]
    return "".join(lines)

def load_words(filename):
    text = load_text(filename)
    words = re.split(r"[\W_]+", text.lower())
    return [w for w in words if w != ""]
#so now you would do alice_words = load_words("alice.txt")
def report(title, words):
    print(title, "TTR:", ttr(words))
    print(title, "TTR (10,000 words):", ttr_first(words))
    print(title, "Average Word Length:", avg_word_len(words))
    print(title, "-ly words per 1,000:", ly_rate(words))
    return ttr_first(words)
#eg ("alice in wonderland", alice_words) if alice_words is already def
def book_to_df(filename, label):
    text = load_text(filename)
    chapters = re.split(r"(?im)^CHAPTER\s+(?:[IVXLCDM]+|\d+)\b", text)
    chapters = chapters[1:]
    rows = []
    chapter_num = 0
    for chapter in chapters:
        chapter_num += 1
        words = re.split(r"[\W_]+", chapter.lower())
        words = [w for w in words if w != ""]
        for w in words:
            rows.append({"word": w, "chapter": chapter_num})
    df = pd.DataFrame(rows)
    df["text"] = label
    return df
#eg alice_df = book_to_df('alice.txt','alice')
def add_columns(df):
    df["length"] = df["word"].str.len()
    df["is_ly"] = df["word"].str.endswith("ly")
    return df

def book_to_spacy_df(filename, label, nlp, chapter_word="CHAPTER"):
    text = load_text(filename)
    chapters = re.split(r"(?m)^" + chapter_word + r"\b.*$", text)
    chapters = chapters[1:]
    rows = []
    chapter_num = 0
    for chapter in chapters:
        chapter_num += 1
        doc = nlp(chapter)
        sentence_num = 0
        for sent in doc.sents:
            sentence_num += 1
            for token in sent:
                if token.is_alpha:
                    rows.append({"word": token.text.lower(),
                                 "lemma": token.lemma_.lower(),
                                 "pos": token.pos_,
                                 "morph": str(token.morph),
                                 "is_stop": token.is_stop,
                                 "sentence": sentence_num,
                                 "chapter": chapter_num})
    df = pd.DataFrame(rows)
    df["text"] = label
    return df
#eg alice_sp = book_to_spacy_df('alice.txt','alice',nlp)
def book_to_svo_df(filename, label, nlp):
    text = load_text(filename)
    chapters = re.split(r"(?im)^CHAPTER\s+(?:[IVXLCDM]+|\d+)\b", text)
    chapters = chapters[1:]
    rows = []
    chapter_num = 0
    for chapter in chapters:
        chapter_num += 1
        doc = nlp(chapter)
        for token in doc:
            if token.pos_ == "VERB":
                subjects = [c for c in token.children if c.dep_ == "nsubj"]
                objects = [c for c in token.children if c.dep_ == "dobj"]
                if subjects and objects:
                    rows.append({"subject": subjects[0].lemma_.lower(),
                                 "verb": token.lemma_.lower(),
                                 "object": objects[0].lemma_.lower(),
                                 "chapter": chapter_num})
    df = pd.DataFrame(rows)
    df["text"] = label
    return df
#example of importing below
def is_a(word, category, lang="eng"):
    for synset in wn.synsets(word, pos=wn.NOUN, lang=lang):
        for path in synset.hypernym_paths():
            if category in path:
                return True
    return False
# food = wn.synset("food.n.01")
# print(is_a("soup", food))
# print(is_a("hatter", food))
def script_of(char):
    return unicodedata.name(char).split()[0]

#print(script_of("γ"), script_of("猫"), script_of("は"))
#  ja = "猫はコウモリを食べるの？"   # 'Do cats eat bats?'

# rows = []
# for c in ja:
#     if c.isalpha():
#         rows.append({"char": c, "script": script_of(c)})

# pd.DataFrame(rows).groupby("script").size()
#---#

#import sys
#sys.path.append("../../../data")   # look for files in data/, too
#import lin301

#alice_words = lin301.load_words("alice.txt")
#lin301.ttr_first(alice_words)

#spacy deets
#token.text 	the word as spelled
#token.lemma_ 	its lemma (went → go)
#token.pos_ 	its part of speech
#token.is_stop 	on spaCy’s stopword list?
#token.is_alpha 	letters only? (no punctuation, no numbers)