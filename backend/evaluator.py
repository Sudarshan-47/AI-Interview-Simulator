from textblob import TextBlob

def evaluate(ans):

    words=len(ans.split())

    grammar = TextBlob(ans).correct()

    sentiment=TextBlob(ans).sentiment.polarity

    confidence="High" if sentiment>0 else "Low"

    score=min(words*2,100)

    return {
        "score":score,
        "confidence":confidence,
        "suggestion":"Add more technical keywords"
    }