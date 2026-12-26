# Changelog

## Version 2.0.0 - Max-Min Ant System

### Améliorations principales

#### Max-Min Ant System (MMAS)
- Implémentation des bornes de phéromones (τ_min, τ_max) pour éviter la stagnation
- Bornes dynamiques calculées automatiquement : τ_max = Q / (ρ × L_best), τ_min = τ_max / (2n)

#### Élitisme
- Seule la meilleure fourmi dépose des phéromones
- Résultat : les phéromones rouges indiquent directement le meilleur chemin trouvé

#### Visualisation améliorée
- Gradient de couleur bleu→vert→jaune→rouge basé sur la concentration de phéromones
- Échelle fixe pour une émergence progressive naturelle
- Suppression du tracé blanc redondant du meilleur chemin

### Nouveaux paramètres

```python
AntColonyOptimizer(
    ...,
    elitism=True,      # Seule la meilleure fourmi dépose (recommandé)
    use_mmas=True,     # Applique les bornes τ_min/τ_max (recommandé)
)
```

### Changements techniques

- Initialisation des phéromones à 0.1 (au lieu de 1.0) pour meilleure visualisation
- Normalisation avec échelle fixe pour progression cohérente des couleurs
- Code simplifié et optimisé

### Références scientifiques

- Stützle, T., & Hoos, H. (2000). MAX-MIN Ant System
- Dorigo, M., & Stützle, T. (2004). Ant Colony Optimization. MIT Press
