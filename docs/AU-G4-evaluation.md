# AU-G4 — Comparaison à l'écoute
Comparer à l'aveugle les mêmes textes, sans retouche de vitesse, avec volume d'écoute comparable.
## Critères
| Critère | Poids | Seuil |
|---|---:|---|
| Naturel humain | 30 | 4.5/5 |
| Prosodie et rythme | 20 | 4/5 |
| Prononciation | 20 | 4/5 |
| Fidélité (omissions, ajouts, répétitions) | 20 | aucun écart |
| Cohérence du timbre | 10 | 4/5 |
Évaluer FR et AR séparément. Rejeter tout moteur qui échoue au naturel ou à la fidélité, même si rapide. Note finale pondérée après écoute, jamais imputée à partir des seuls paramètres techniques.
## Pilote 1
Run 49799071255 : WAV FR et AR générés sur CPU ; conversion MP3 échouée car FFmpeg absent. WAV récupérés : FR 4.4 s, AR 5.76 s, PCM mono 16 bits 24 kHz. Audition et contrôle textuel non effectués.
## Comparaison en cours
- Chatterbox corrigé : https://github.com/moudettir/audiobook-studio/actions/runs/49799866294
- VoxCPM2 : https://github.com/moudettir/audiobook-studio/actions/runs/49799963411
La voix intégrée Chatterbox et le narrateur généré VoxCPM2 sont des candidats, pas un casting définitif.

## Retour auteur — 16 décembre 2026
Chatterbox V3 : naturel FR 3,5/5 ; AR 4/5. Demande : ralentir légèrement, explorer une référence vocale humaine consentie. Comparer 0,95x et 0,90x par FFmpeg atempo sans changement intentionnel de hauteur. Ne pas valider le moteur avant réécoute. Références privées uniquement, consentement et droits documentés, pas de dépôt public ni artefact public pour les voix personnelles.

## Décision auteur
Chatterbox validé comme moteur principal de production. Les deux pilotes CPU ont terminé avec succès (AU-G2 49799866294, AU-G3 49799963411). AU-G5 : créer quatre références synthétiques originales via VoxCPM2, les tester en FR/AR via Chatterbox V3. Les vitesses provisoires sont 0,90 narrateur, 1,00 curieux, 0,95 assuré et passante. Validation distincte des voix et de la fidélité encore requise ; aucune imitation de personne réelle sans autorisation.
