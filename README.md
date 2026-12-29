# GlobalTech Retail Multi-Lingual Chatbot Prototype

Strategy memo and Gemini API prototype for the GlobalTech Retail support chatbot upgrade.

## Contents

```
project/
├── src/
│   └── gemini_bot_prototype.py
├── docs/
│   └── strategy_memo.md
├── data/
│   └── sample_translations.csv
├── .env.example
└── README.md
```

## Running the prototype

```
cp .env.example .env
# put your key in .env, or export it directly:
export GEMINI_API_KEY=your_key_here
python src/gemini_bot_prototype.py
```

Requires Python 3.9 or later and `pip install google-generativeai`.

The script reads the key from `GEMINI_API_KEY`, falling back to `GOOGLE_API_KEY`, and never stores it in the source. It builds the prompt from the negative prompting rules in `SYSTEM_INSTRUCTION`, calls `model.generate_content` on `gemini-pro`, prints `response.text`, and wraps the call in a try except block that reports a bad key or a network failure instead of printing a fabricated reply.

## About the run recorded for this submission

No Gemini API key was available in the environment where this was built, so no live model call was made and none is claimed. Running the script without a key prints the prompt that would be sent and then a fixed, hand written reply labelled in the output as an offline deterministic stand-in. That label is there so nobody mistakes the sample text for a model response. With a key present the same script takes the live path and calls the API.

## The memo

`docs/strategy_memo.md` covers the generative versus discriminative argument, the negative prompting strategy and its limits, and the evaluation plan. The BLEU figures in section 3 come from a real run over `data/sample_translations.csv`: corpus BLEU 0.2538, mean sentence BLEU 0.2219.
