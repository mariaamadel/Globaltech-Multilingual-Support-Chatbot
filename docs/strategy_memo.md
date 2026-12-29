# STRATEGY MEMO: GlobalTech Retail Multi-Lingual Chatbot Upgrade

**To:** GlobalTech Retail Leadership Team
**From:** Mariam Adel, Junior AI Consultant, NexusGen AI
**CC:** Marcus Chen, Senior AI Solutions Architect
**Date:** 29 December 2026
**Subject:** Transition Strategy for Generative AI Customer Support

---

## Section 1: Why Generative AI (Compare Generative vs Discriminative)

A discriminative model learns to draw a boundary. It is trained on examples of input and label, and at run time it looks at a customer message and picks the label that fits best: refund request, delivery query, complaint, password reset. GlobalTech's current system is an extreme version of this, where a person wrote the rules by hand and the model chooses between outcomes that were fixed in advance. It is fast, it is predictable, and it cannot answer anything it was not given a rule for. A generative model is trained to produce text itself, one token at a time, from the patterns in its training data. It does not choose from a list. It writes a reply, and that is a different capability rather than a better classifier.

That difference is what makes the upgrade possible. A multi-lingual support desk built on a classifier needs an intent taxonomy, a labelled training set and a separate model for each language, because the label space has to be defined before training starts. A generative model handles French, Spanish and German from the same weights, answers questions that were never in a taxonomy, and writes a reply that reads like a person wrote it. For GlobalTech that means one deployment covering every market instead of one per language, and it means the long tail of unusual questions stops falling out of the system entirely.

The trade is that a generative model can be wrong in fluent, confident prose. A classifier that fails returns a label nobody wanted; a generative model that fails can invent a returns policy and sound authoritative while doing it. That is a real risk and it is why sections 2 and 3 of this memo matter as much as this one. The recommendation is to move to a generative model with the safety layer and the evaluation plan described below, not to move and hope.

## Section 2: Prompting Strategy (Explain Negative Prompting)

Negative prompting is the practice of telling the model what not to do, explicitly and by name, rather than trusting it to infer the boundary from a description of the role. A prompt that says "you are a helpful retail assistant" leaves the model to decide what helpful means in a hostile conversation. A prompt that says "do not provide legal advice, do not match a hostile tone, do not invent policy" removes those choices.

The prototype in `src/gemini_bot_prototype.py` carries eight of those rules, covering tone, legal advice, profanity, invented policy and sensitive data. They are in the system instruction, which means they apply to every turn rather than to one message, and they are phrased as prohibitions because a prohibition is what a language model is most reliable at following. The sample query in the script is deliberately hostile and asks for legal advice about suing GlobalTech. The rules give the model a way to decline that specific request while still being useful: it can log the fault, offer a return, and hand the case to a person.

We should be honest with GlobalTech about what this buys. Negative prompting is a strong prior, not a guarantee. It makes the prohibited behaviour unlikely, and it is the cheapest and most effective single control we have, but a model can still produce a reply that violates a rule, especially under adversarial input. So the prompt is one layer. Behind it we will put an output filter that blocks replies containing legal advice or profanity before they reach a customer, a grounding step so that policy answers come from GlobalTech's own documents rather than from the model's memory, and a human review queue for any conversation the filter flags. Prompt, filter, grounding and review, in that order.

## Section 3: Evaluation Plan (When to use BLEU score vs Human-in-the-loop)

For translation, we can measure quality objectively because there is a reference. GlobalTech's `sample_translations.csv` holds 20 English support questions with a human French translation and a machine translation for each. BLEU compares the machine output to the reference by counting matching word sequences and penalising output that is longer than the reference. I ran it on the file: corpus BLEU is 0.2538, the mean sentence BLEU is 0.2219, and the scores range from 0.025 on item 6 to 0.600 on item 4. 19 of the 20 sentences score below 0.5.

That last number is the useful lesson, because most of those translations are perfectly good. Unigram overlap is 0.5993 while four gram overlap is 0.2538: the individual words are mostly right and the phrasing is what differs. Item 3 renders "my credit card was charged twice" as "ma carte bleue a été facturée deux fois", which a French customer would understand immediately, but BLEU counts "carte bleue" against "carte de crédit" as a miss. BLEU rewards using the same words in the same order, and translation has many correct answers. So BLEU is the right tool for tracking a translation system against a fixed reference set over time, and it is the wrong tool for judging whether a single translation is acceptable.

For the chat itself BLEU does not work at all, and we should say so before GlobalTech asks. There is no reference answer to compare against, because the correct reply depends on the customer, the order and the day. Two replies can be equally correct and share almost no words, and a reply that shares many words with a good answer can still contain one invented fact that makes it harmful. BLEU would score the second one well. Chat quality therefore goes to humans: a structured review rubric covering accuracy, tone, policy compliance and whether the customer's problem was actually solved, run on a sample of live conversations every week, plus A/B testing against the current system on resolution rate, repeat contact rate and customer satisfaction. The rubric is what catches a confident wrong answer, and no automatic metric we have will.

Per sentence scores from the run, for reference:

| ID | Machine translation | Sentence BLEU |
|---|---|---|
| 1 | Je voudrais retourner cet article défectueux pour obtenir un remboursement total. | 0.417 |
| 2 | Quand est-ce que ma commande arrive ? Le suivi n'est pas mis à jour depuis 3 jours. | 0.248 |
| 3 | Ma carte bleue a été facturée deux fois pour la même opération. | 0.374 |
| 4 | J'ai oublié le mot de passe et je ne peux pas me connecter à mon compte GlobalTech. | 0.600 |
| 5 | Avez-vous ce modèle de portable en argent ? | 0.176 |
| 6 | Comment appliquer une carte cadeau à la caisse ? | 0.025 |
| 7 | Quels sont les horaires d'ouverture du magasin centre-ville le dimanche ? | 0.257 |
| 8 | Je n'ai pas eu les points de fidélité pour l'achat de la semaine passée. | 0.306 |
| 9 | Le paquet est arrivé hier mais l'écran était cassé. | 0.190 |
| 10 | Est-ce que cet appareil électronique a une garantie fabricant de 2 ans ? | 0.082 |
| 11 | Je voudrais parler avec un agent pour faire une plainte. | 0.033 |
| 12 | Est-ce que je peux changer l'adresse d'expédition d'une commande faite il y a une heure ? | 0.313 |
| 13 | L'article que je souhaite est épuisé. Sera-t-il bientôt de retour en stock ? | 0.115 |
| 14 | Le code promo 'SUMMER20' ne marche pas dans mon panier d'achat. | 0.171 |
| 15 | Supprimez mon compte s'il vous plaît et effacez mes informations privées. | 0.062 |
| 16 | Est-ce que GlobalTech fait correspondre le prix si c'est moins cher autre part ? | 0.065 |
| 17 | Expédiez-vous au Canada et quels sont les droits de douane ? | 0.293 |
| 18 | Où puis-je trouver le mode d'emploi du thermostat intelligent ? | 0.321 |
| 19 | L'application plante à chaque fois que j'essaie de changer ma facturation. | 0.229 |
| 20 | Merci pour votre assistance, le problème est réglé. | 0.162 |

