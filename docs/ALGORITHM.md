# Explication de l'algorithme ACO (Ant Colony Optimization)

## 1. Principe biologique

Dans la nature, les fourmis communiquent indirectement via des phéromones :
- Une fourmi dépose des phéromones sur son chemin
- D'autres fourmis détectent ces phéromones et ont tendance à suivre les chemins qui en contiennent le plus
- Les phéromones s'évaporent avec le temps
- Les chemins courts sont parcourus plus rapidement, donc les phéromones s'y accumulent plus vite
- Le système converge naturellement vers les chemins les plus courts

## 2. Application au TSP

### Initialisation
- Créer une matrice de phéromones (τ) initialisée à 1 pour tous les chemins
- Définir les paramètres : α (influence des phéromones), β (influence de la distance), ρ (évaporation)

### Boucle principale (pour chaque itération)

#### Étape 1 : Construction des solutions
Pour chaque fourmi :
1. Partir d'une ville aléatoire
2. Choisir la prochaine ville selon la probabilité :

   ```
   P(i→j) = [τ(i,j)^α × η(i,j)^β] / Σ[τ(i,k)^α × η(i,k)^β]
   ```
   
   où :
   - τ(i,j) = phéromones sur le chemin i→j
   - η(i,j) = visibilité = 1/distance(i,j)
   - α = importance des phéromones
   - β = importance de la distance

3. Répéter jusqu'à visiter toutes les villes
4. Retourner à la ville de départ

#### Étape 2 : Mise à jour des phéromones

1. **Évaporation** (pour tous les chemins) :
   ```
   τ(i,j) = (1 - ρ) × τ(i,j)
   ```

2. **Dépôt** (pour chaque fourmi ayant trouvé une solution) :
   ```
   τ(i,j) = τ(i,j) + Q/L
   ```
   où :
   - Q = constante
   - L = longueur totale du chemin de la fourmi

#### Étape 3 : Mémorisation
- Garder la meilleure solution trouvée jusqu'à présent

## 3. Paramètres et leur influence

### α (alpha) - Influence des phéromones
- **Faible (< 1)** : Les fourmis explorent plus librement
- **Élevé (> 1)** : Les fourmis suivent fortement les chemins déjà empruntés
- **Recommandé** : 1.0

### β (beta) - Influence de la distance
- **Faible (< 2)** : Moins d'importance à la distance, plus d'exploration
- **Élevé (> 2)** : Forte préférence pour les chemins courts
- **Recommandé** : 2.0 à 5.0

### ρ (rho) - Taux d'évaporation
- **Faible (< 0.3)** : Les phéromones persistent longtemps, risque de convergence prématurée
- **Élevé (> 0.7)** : Les phéromones disparaissent vite, perte de mémoire
- **Recommandé** : 0.3 à 0.7

### Q - Constante de dépôt
- Influence la quantité de phéromones déposées
- **Recommandé** : 100 (à ajuster selon l'échelle des distances)

### Nombre de fourmis
- **Trop peu** : Exploration insuffisante
- **Trop nombreuses** : Temps de calcul élevé sans gain
- **Recommandé** : Entre 10 et 50, souvent égal au nombre de villes

### Nombre d'itérations
- Dépend de la taille du problème
- Observer la convergence pour déterminer le bon nombre
- **Recommandé** : 100 à 500 pour des problèmes moyens

## 4. Avantages et inconvénients

### Avantages
✓ Trouve de bonnes solutions pour le TSP
✓ Peut échapper aux optima locaux
✓ Parallélisable (plusieurs fourmis indépendantes)
✓ Adaptatif (s'ajuste automatiquement)
✓ Peut être utilisé pour d'autres problèmes d'optimisation

### Inconvénients
✗ Pas de garantie d'optimalité
✗ Nombreux paramètres à ajuster
✗ Peut converger prématurément
✗ Plus lent que des heuristiques déterministes pour des petits problèmes

## 5. Variantes

- **Ant System (AS)** : Version de base (celle implémentée ici)
- **Ant Colony System (ACS)** : Règle de transition modifiée, mise à jour locale
- **Max-Min Ant System (MMAS)** : Borne les valeurs de phéromones
- **Rank-Based Ant System** : Seules les meilleures fourmis déposent des phéromones
- **Elitist Ant System** : La meilleure solution dépose plus de phéromones

## 6. Applications réelles

- Routage de véhicules
- Ordonnancement de tâches
- Routage de réseaux (télécom, Internet)
- Optimisation de tournées de livraison
- Design de circuits électroniques
- Planification de production
