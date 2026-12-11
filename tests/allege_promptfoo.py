"""Crée un export lisible à partir d'un fichier JSON de Promptfoo."""

import argparse
import json
from pathlib import Path


def lire_reponse(sortie):
    """Affiche le JSON du modèle comme un objet, sans corriger ses valeurs."""
    if isinstance(sortie, str):
        try:
            return json.loads(sortie)
        except json.JSONDecodeError:
            # Conserver le texte permet de lire aussi les réponses hors format.
            return sortie
    return sortie


def alleger_test(test):
    variables = test.get("vars") or test.get("testCase", {}).get("vars", {})
    resultat = test.get("gradingResult") or {}

    # Reprendre le verdict de Promptfoo pour chacune des assertions évaluées.
    assertions = []
    for composant in resultat.get("componentResults", []):
        assertion = dict(composant.get("assertion") or {})
        assertion["reussie"] = composant.get("pass")
        if composant.get("pass") is False and composant.get("reason"):
            assertion["motif"] = composant["reason"]
        assertions.append(assertion)

    ligne = {
        "modele": test.get("provider", {}).get("id"),
        "question": variables.get("question"),
        "reponse": lire_reponse((test.get("response") or {}).get("output")),
        "latence_ms": test.get("latencyMs"),
        "promptfoo_reussi": test.get("success"),
        "assertions": assertions,
    }
    # Ces identifiants relient les deux requêtes d'un test métamorphique.
    for champ in ("id_paire", "variante"):
        if champ in variables:
            ligne[champ] = variables[champ]
    if test.get("error"):
        ligne["erreur"] = test["error"]
    return ligne


def alleger_export(export):
    evaluation = export["results"]
    cas = evaluation["results"]
    # Stocker les modèles de prompt une seule fois, hors de la liste des tests.
    prompts = list(dict.fromkeys(
        element["raw"] for element in evaluation.get("prompts", [])
    ))
    lignes = [alleger_test(test) for test in cas]
    if len(prompts) > 1:
        for ligne, test in zip(lignes, cas):
            prompt = (test.get("prompt") or {}).get("label")
            if prompt in prompts:
                ligne["indice_prompt"] = prompts.index(prompt)
    bilan = {
        cle: evaluation.get("stats", {}).get(cle)
        for cle in ("successes", "failures", "errors", "durationMs")
    }
    return {
        "evaluation": export.get("evalId"),
        "prompts": [{"raw": prompt} for prompt in prompts],
        "bilan_promptfoo": bilan,
        "tests": lignes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entree", type=Path, help="Export JSON brut de Promptfoo")
    parser.add_argument("sortie", type=Path, help="Fichier JSON allégé à créer")
    args = parser.parse_args()
    if args.entree.resolve() == args.sortie.resolve():
        parser.error("Choisir un fichier de sortie différent de l'export brut.")
    export = json.loads(args.entree.read_text(encoding="utf-8"))
    resultat = alleger_export(export)
    args.sortie.write_text(
        json.dumps(resultat, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
