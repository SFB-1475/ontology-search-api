import nltk
#nltk.download('wordnet')
from nltk.corpus import wordnet as wn
import re

#class Wordnet_collection:

     
class Wordnet_collector:
    def __init__(self):
        self.download_corpus()
        self.queries= {}
    def download_corpus(self):
        if not nltk.data.find('corpora/wordnet.zip'):
            nltk.download('wordnet')
    def collect_queries(self):
        n = 0
        for word in wn.all_synsets():
            hyponyms = word.hyponyms()
            word = self.clean_word(word._name)
            for hyponym in hyponyms:
                clean_hyponym = self.clean_word(hyponym._name)
                if word in self.queries:
                    self.queries[word].append(clean_hyponym)
                else:
                    self.queries[word] = [clean_hyponym]
                n += 1
            if n > 10000:
                break
    def clean_word(self, word):
        word = re.sub("\.(n|l|v).*", "", word)
        word = re.sub("_|\+", " ", word)
        return word
    

        
            
            
            

collector = Wordnet_collector()
collector.collect_queries()




