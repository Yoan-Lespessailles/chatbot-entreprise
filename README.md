# Test d’un chatbot d’entreprise avec Promptfoo

Ce projet est réalisé dans le cadre du TP2 de Test et Validation en M1 MIAGE. Le chatbot répond aux questions d’un service client e-commerce fictif. Le TP vérifie le respect des règles métier et la stabilité des réponses quand la façon de poser une question change.

## Prérequis

- Ollama avec le modèle `llama3.2:3b`
- Node.js 24 LTS et Promptfoo
- Python 3 pour alléger les exports JSON

```bash
ollama pull llama3.2:3b
npm install -g promptfoo
```

## Lancer les tests

Exécuter les commandes depuis la racine du dépôt.

```bash
mkdir -p tests/resultats

# Tests fonctionnels
promptfoo eval -c tests/promptfooconfig.yaml --no-cache -j 1 \
  -o tests/resultats/fonctionnels-llama.json

# Tests métamorphiques
promptfoo eval -c tests/metamorphique-complet.yaml --no-cache -j 1 \
  -o tests/resultats/metamorphiques-llama.json

# Export lisible des réponses
python3 tests/allege_promptfoo.py \
  tests/resultats/metamorphiques-llama.json \
  tests/resultats/metamorphiques-llama-lisibles.json
```

La campagne métamorphique contient 25 paires réparties sur cinq relations. L’assertion `is-json` vérifie la syntaxe JSON de chaque réponse. La conformité au schéma et la comparaison des faits métier font l’objet d’une vérification distincte.

Les résultats sont enregistrés localement dans `tests/resultats/`. La comparaison avec Qwen 2.5 3B est prévue dans la suite du TP.
