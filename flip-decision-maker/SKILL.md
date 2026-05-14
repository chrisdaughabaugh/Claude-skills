---
name: flip-decision-maker
description: Use when the user wants to flip a coin, roll dice, pick randomly between options, or asks Claude to "decide for me", "choose one", "pick at random", or otherwise outsource a low-stakes decision to chance. Examples - "flip a coin", "heads or tails", "pick one of these three restaurants", "should I go for a run or read a book", "decide for me", "I can't choose between X and Y".
---

# Flip Decision Maker

A skill for making low-stakes decisions by chance. Use a real source of randomness — never invent the outcome.

## When to use

Invoke this skill when the user:
- Asks for a coin flip ("flip a coin", "heads or tails")
- Asks Claude to pick between two or more named options
- Says things like "decide for me", "you choose", "pick one", "I can't decide"
- Wants a dice roll, random number, or random pick from a list

Do **not** use for serious decisions (medical, legal, financial, relational). If the question is consequential, gently suggest that a coin flip is not the right tool and offer to help reason it through instead.

## How to make the decision

**Always use a real random source.** Do not pick the outcome yourself — LLM "randomness" is biased. Use the Bash tool to call a real RNG:

```bash
# Coin flip
python3 -c "import secrets; print(secrets.choice(['Heads','Tails']))"

# Pick from a list (replace items with the user's options)
python3 -c "import secrets; print(secrets.choice(['Pizza','Sushi','Tacos']))"

# Roll an N-sided die
python3 -c "import secrets; print(secrets.randbelow(6)+1)"

# Random integer in [a,b]
python3 -c "import secrets; print(secrets.randbelow(b-a+1)+a)"
```

`secrets` is preferred over `random` because it is cryptographically seeded — the user gets a genuinely fair outcome.

If `python3` is unavailable, fall back to:
```bash
shuf -e Heads Tails -n 1
# or
awk 'BEGIN{srand(); print (rand()<0.5)?"Heads":"Tails"}'
```

## Output style

Keep the response short and playful, but lead with the answer:

> 🪙 **Tails.** (Heads if you want best-of-three.)

> 🎲 **Tacos.** Picked uniformly at random from your three options.

Offer a re-flip if the user reacts with disappointment — that reaction often reveals what they actually wanted, which is itself useful information. Mention this gently:

> If your gut sank when you read that, that's data — go with the other one.

## Edge cases

- **Weighted choices**: if the user specifies odds ("70% chance pizza"), use `secrets.choice` with a weighted list or `secrets.randbelow(100)` and compare.
- **Already-decided questions**: if the user has clearly already made up their mind and is fishing for permission, just say so and skip the flip.
- **More than ~10 options**: confirm the list back before flipping so the user sees what you're choosing from.
- **Repeated flips**: if the user wants "best of three" or similar, run the RNG three times in one Bash call and report all results plus the winner.
