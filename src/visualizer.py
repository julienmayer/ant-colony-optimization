"""
Visualization utilities for Ant Colony Optimization
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from src.aco import AntColonyOptimizer


class ACOVisualizer:
    """
    Visualization class for Ant Colony Optimization algorithm.

    Provides real-time animated visualization of the optimization process,
    including pheromone trails with color gradient, convergence, and solution distribution.

    Parameters
    ----------
    aco : AntColonyOptimizer
        The ACO instance to visualize
    delay : int, default=150
        Delay between animation frames in milliseconds
    fullscreen : bool, default=True
        Whether to display in fullscreen mode

    Examples
    --------
    >>> aco = AntColonyOptimizer(cities, num_ants=25, num_iterations=100)
    >>> visualizer = ACOVisualizer(aco)
    >>> visualizer.animate()
    """

    def __init__(
        self, aco: AntColonyOptimizer, delay: int = 150, fullscreen: bool = True
    ):
        self.aco = aco
        self.delay = delay
        self.fullscreen = fullscreen

    def animate(self):
        """Start the real-time animation of the optimization process."""
        fig = plt.figure(figsize=(20, 11), facecolor="#1a1a1a")
        gs = fig.add_gridspec(
            2, 3, hspace=0.3, wspace=0.25, left=0.05, right=0.98, top=0.94, bottom=0.12
        )

        ax_map = fig.add_subplot(gs[:, 0:2])
        ax_convergence = fig.add_subplot(gs[0, 2])
        ax_distribution = fig.add_subplot(gs[1, 2])

        if self.fullscreen:
            manager = plt.get_current_fig_manager()
            try:
                manager.full_screen_toggle()
            except AttributeError:
                try:
                    manager.window.showMaximized()
                except AttributeError:
                    pass

        def init():
            return []

        def update(frame):
            # Check termination conditions
            if self.aco.current_iteration >= self.aco.num_iterations:
                anim.event_source.stop()
                return []

            # Check convergence
            if (
                self.aco.convergence_threshold > 0
                and self.aco.iterations_without_improvement
                >= self.aco.convergence_threshold
            ):
                print(
                    f"\n✓ Convergence atteinte après {self.aco.current_iteration} itérations"
                )
                print(
                    f"  (Pas d'amélioration depuis {self.aco.convergence_threshold} itérations)"
                )
                anim.event_source.stop()
                return []

            if not self.aco.step():
                anim.event_source.stop()
                return []
            distances = [distance for _, distance in self.aco.current_paths]

            print(
                f"Iteration {self.aco.current_iteration} - "
                f"Best: {self.aco.best_distance:.2f}"
            )

            # Clear and redraw
            ax_map.clear()
            ax_convergence.clear()
            ax_distribution.clear()

            self._draw_map(ax_map)
            self._draw_convergence(ax_convergence)
            self._draw_distribution(ax_distribution, distances)

            return []

        anim = animation.FuncAnimation(
            fig, update, init_func=init, interval=self.delay, blit=True, repeat=False
        )
        plt.show()

        return anim

    def _draw_map(self, ax):
        """Draw the map with pheromone trails and best path."""
        ax.set_facecolor("#1a1a1a")
        mode_label = "MMAS" if self.aco.elitism and self.aco.use_mmas else "AS"
        ax.set_title(
            f"Algorithme Colonie de Fourmis ({mode_label}) - "
            f"Itération {self.aco.current_iteration} | "
            f"Meilleure distance: {self.aco.best_distance:.2f}",
            fontsize=14,
            fontweight="bold",
            pad=12,
            color="white",
        )
        ax.set_xlabel("X", fontsize=12, labelpad=10, color="white")
        ax.set_ylabel("Y", fontsize=12, labelpad=10, color="white")
        ax.tick_params(colors="white")

        # COUCHE 2: Phéromones avec gradient bleu→jaune→rouge
        # Visualisation des phéromones avec gradient de couleur
        cmap = plt.cm.turbo
        SCALE_FIXE = 0.3

        for i in range(self.aco.num_cities):
            for j in range(i + 1, self.aco.num_cities):
                pheromone_level = self.aco.pheromones[i][j]
                intensity = np.clip(pheromone_level / SCALE_FIXE, 0, 1)

                if intensity > 0.05:
                    ax.plot(
                        [self.aco.cities_coords[i][0], self.aco.cities_coords[j][0]],
                        [self.aco.cities_coords[i][1], self.aco.cities_coords[j][1]],
                        "-",
                        color=cmap(intensity),
                        alpha=0.3 + intensity * 0.5,
                        linewidth=0.5 + intensity * 4,
                        zorder=1,
                    )

        # Villes
        ax.plot(
            self.aco.cities_coords[:, 0],
            self.aco.cities_coords[:, 1],
            "o",
            color="#AAAAAA",
            markersize=16,
            alpha=0.3,
            zorder=6,
        )
        ax.plot(
            self.aco.cities_coords[:, 0],
            self.aco.cities_coords[:, 1],
            "o",
            color="#EEEEEE",
            markersize=11,
            zorder=7,
            markeredgecolor="#FFFFFF",
            markeredgewidth=1.5,
        )

        # Numéros des villes
        if self.aco.num_cities <= 40:
            for i, (x, y) in enumerate(self.aco.cities_coords):
                ax.annotate(
                    f"{i}",
                    (x, y),
                    xytext=(0, 0),
                    textcoords="offset points",
                    ha="center",
                    va="center",
                    color="#1a1a1a",
                    fontweight="bold",
                    fontsize=8,
                    zorder=5,
                )

        ax.grid(True, alpha=0.15, linestyle="--", color="#444444")
        ax.axis("equal")

        # Informations en bas
        if self.aco.history_best:
            improvement = (
                (self.aco.history_best[0] - self.aco.best_distance)
                / self.aco.history_best[0]
                * 100
            )
            mode = (
                "MMAS + Élitisme"
                if self.aco.elitism and self.aco.use_mmas
                else "AS Classique"
            )
            info_text = (
                f"Villes: {self.aco.num_cities} | Fourmis: {self.aco.num_ants} | "
                f"Mode: {mode} | "
                f"α={self.aco.alpha} β={self.aco.beta} ρ={self.aco.evaporation_rate} | "
                f"Amélioration: {improvement:.1f}%\n"
                f"Couleur (bleu→jaune→rouge): concentration phéromones\n"
            )

            ax.text(
                0.5,
                -0.13,
                info_text,
                transform=ax.transAxes,
                ha="center",
                fontsize=10,
                style="italic",
                color="#aaaaaa",
            )

    def _draw_convergence(self, ax):
        """Draw the convergence plot."""
        ax.set_facecolor("#1a1a1a")

        # Statut de convergence
        converged = (
            self.aco.convergence_threshold > 0
            and self.aco.iterations_without_improvement
            >= self.aco.convergence_threshold
        )
        status = "✓ CONVERGÉ" if converged else "En cours..."
        status_color = "#66BB6A" if converged else "#FFA726"

        title = f"Évolution des distances - {status}"
        ax.set_title(title, fontweight="bold", fontsize=12, color=status_color)
        ax.tick_params(colors="#bbbbbb")
        ax.spines["bottom"].set_color("#444444")
        ax.spines["top"].set_color("#444444")
        ax.spines["left"].set_color("#444444")
        ax.spines["right"].set_color("#444444")

        if self.aco.history_best:
            iterations = range(1, len(self.aco.history_best) + 1)
            ax.fill_between(
                iterations,
                self.aco.history_best,
                self.aco.history_worst,
                alpha=0.25,
                color="#64B5F6",
                label="Plage",
            )
            ax.plot(
                iterations,
                self.aco.history_best,
                "-",
                color="#66BB6A",
                linewidth=3,
                label="Meilleure",
                marker="o",
                markersize=4,
            )
            ax.plot(
                iterations,
                self.aco.history_avg,
                "--",
                color="#42A5F5",
                linewidth=2,
                label="Moyenne",
                alpha=0.8,
            )
            ax.plot(
                iterations,
                self.aco.history_worst,
                ":",
                color="#EF5350",
                linewidth=2,
                label="Pire",
                alpha=0.6,
            )

            # Ligne de convergence
            if self.aco.iterations_without_improvement > 0:
                convergence_iter = (
                    len(self.aco.history_best)
                    - self.aco.iterations_without_improvement
                    + 1
                )
                ax.axvline(
                    convergence_iter,
                    color="#FFA726" if not converged else "#66BB6A",
                    linestyle="--",
                    linewidth=2,
                    alpha=0.7,
                    label=f"Convergence ({self.aco.iterations_without_improvement}/{self.aco.convergence_threshold})",
                )

            legend = ax.legend(loc="upper right", fontsize=9, framealpha=0.95)
            legend.get_frame().set_facecolor("#2a2a2a")
            legend.get_frame().set_edgecolor("#666666")
            for text in legend.get_texts():
                text.set_color("#dddddd")

        ax.set_xlabel("Itération", fontsize=10, color="#bbbbbb")
        ax.set_ylabel("Distance", fontsize=10, color="#bbbbbb")
        ax.grid(True, alpha=0.15, linestyle="--", color="#444444")

        # Axe X dynamique : s'adapte au nombre réel d'itérations
        current_iter = len(self.aco.history_best)
        if current_iter > 0:
            # Ajoute 10% de marge à droite
            ax.set_xlim(1, current_iter)

    def _draw_distribution(self, ax, distances):
        """Draw the distribution histogram."""
        ax.set_facecolor("#1a1a1a")
        ax.set_title(
            "Distribution itération actuelle",
            fontweight="bold",
            fontsize=12,
            color="#dddddd",
        )
        ax.tick_params(colors="#bbbbbb")
        ax.spines["bottom"].set_color("#444444")
        ax.spines["top"].set_color("#444444")
        ax.spines["left"].set_color("#444444")
        ax.spines["right"].set_color("#444444")

        if distances:
            n_bins = min(15, max(5, self.aco.num_ants // 3))
            ax.hist(
                distances,
                bins=n_bins,
                color="#64B5F6",
                edgecolor="#90CAF9",
                alpha=0.7,
                linewidth=1.5,
            )
            ax.axvline(
                self.aco.best_distance,
                color="#66BB6A",
                linestyle="--",
                linewidth=3,
                label=f"Meilleur: {self.aco.best_distance:.1f}",
            )
            ax.axvline(
                np.mean(distances),
                color="#FFA726",
                linestyle="--",
                linewidth=2.5,
                label=f"Moyenne: {np.mean(distances):.1f}",
            )
            legend = ax.legend(fontsize=9, framealpha=0.95)
            legend.get_frame().set_facecolor("#2a2a2a")
            legend.get_frame().set_edgecolor("#666666")
            for text in legend.get_texts():
                text.set_color("#dddddd")
            ax.set_xlabel("Distance", fontsize=10, color="#bbbbbb")
            ax.set_ylabel("Nb fourmis", fontsize=10, color="#bbbbbb")
            ax.grid(True, alpha=0.15, axis="y", linestyle="--", color="#444444")

    def plot_final_result(self):
        """Plot the final optimization result (static)."""
        _, axes = plt.subplots(1, 2, figsize=(14, 6))

        if self.fullscreen:
            manager = plt.get_current_fig_manager()
            try:
                manager.full_screen_toggle()
            except AttributeError:
                try:
                    manager.window.showMaximized()
                except AttributeError:
                    pass

        ax_map, ax_convergence = axes

        # Plot best path
        ax_map.set_title(f"Meilleur chemin (Distance: {self.aco.best_distance:.2f})")

        if self.aco.best_path:
            for i in range(len(self.aco.best_path) - 1):
                city1 = self.aco.best_path[i]
                city2 = self.aco.best_path[i + 1]
                ax_map.plot(
                    [
                        self.aco.cities_coords[city1][0],
                        self.aco.cities_coords[city2][0],
                    ],
                    [
                        self.aco.cities_coords[city1][1],
                        self.aco.cities_coords[city2][1],
                    ],
                    "b-",
                    linewidth=1.5,
                )

        ax_map.plot(
            self.aco.cities_coords[:, 0],
            self.aco.cities_coords[:, 1],
            "ro",
            markersize=10,
        )

        if self.aco.num_cities <= 30:
            for i, (x, y) in enumerate(self.aco.cities_coords):
                ax_map.annotate(
                    f"{i}",
                    (x, y),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8,
                )

        if self.aco.best_path:
            start_city = self.aco.best_path[0]
            ax_map.plot(
                self.aco.cities_coords[start_city][0],
                self.aco.cities_coords[start_city][1],
                "go",
                markersize=15,
                label="Départ",
            )

        ax_map.set_xlabel("X")
        ax_map.set_ylabel("Y")
        ax_map.legend()
        ax_map.grid(True)
        ax_map.axis("equal")

        # Plot convergence
        ax_convergence.plot(self.aco.history_best, "b-", linewidth=2)
        ax_convergence.set_xlabel("Itération")
        ax_convergence.set_ylabel("Meilleure distance")
        ax_convergence.set_title("Convergence de l'algorithme")
        ax_convergence.grid(True)

        plt.tight_layout()
        plt.show()
