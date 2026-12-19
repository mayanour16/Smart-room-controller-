# Smart-room-controller

Simulation 24h d'un contrôleur intelligent de pièce (température et CO2, pièce 6 x 5 x 3 m) en Python avec validation des capteurs, mode Éco, hystérésis et comparaison des scénarios A et B.

## Binôme
- kachroud maya nourhane 222231470513
-  Benlaribi Imene 222231318217

## Description du projet

Ce projet modélise et simule l'évolution thermique et du CO2 d'une pièce sur 24 heures en Python, dans le cadre d'un projet académique, en comparant un fonctionnement constant (**Scénario A**) à un contrôleur intelligent (**Scénario B**).

**Objectif** : suivre la température intérieure, le taux de CO2, la consommation énergétique (kWh) et les heures d'inconfort tout en protégeant le système par validation des capteurs, mode secours et bornage des puissances.


## Architecture du projet
Capteurs -> Validation/Sécurité -> Contrôleur (Éco / Hystérésis / CO2) ou Mode SECOURS -> Actionneurs -> Modèle physique 24h -> Bilan & Graphiques
