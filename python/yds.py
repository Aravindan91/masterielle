"""Algorithme YDS (Yao-Demers-Shenker, FOCS 1995).

Rappel du problème
------------------
Une instance est une liste de tâches ``(release, deadline, work)``. Le processeur tourne à une
vitesse ``s(t) >= 0`` réglable, exécute une seule tâche à la fois, et les tâches sont
préemptives (interruptibles et reprenables). La puissance vaut ``s**2``, donc l'énergie est
``∫ s(t)² dt``.

À vitesse constante ``s``, exécuter ``w`` unités de travail coûte ``w / s`` de temps et
``w * s`` d'énergie : **énergie = travail × vitesse**.

YDS en 5 étapes
---------------
1. Points remarquables : toutes les dates ``release`` et ``deadline``, triées.
2. Charge d'un intervalle ``[a, b]`` : travail des tâches **entièrement contenues** dans
   ``[a, b]``. Densité = charge / (b - a).
3. Intervalle le plus chargé ``I*`` : densité maximale.
4. Sur ``I*`` : vitesse constante = densité de ``I*``, tâches ordonnées par date limite
   croissante (EDF).
5. Retirer ces tâches, recommencer sur le temps restant.

Tous les temps et toutes les vitesses sont des fractions exactes (``Fraction``), pour éviter
les erreurs d'arrondi et rester cohérent avec les rationnels ``ℚ`` utilisés en Lean.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Job:
    """Une tâche : disponibilité, date limite, quantité de travail."""

    id: int
    release: Fraction
    deadline: Fraction
    work: Fraction

    def __post_init__(self) -> None:
        if self.release > self.deadline:
            raise ValueError(f"tâche {self.id} : release > deadline")
        if self.work < 0:
            raise ValueError(f"tâche {self.id} : work < 0")


@dataclass(frozen=True)
class Segment:
    """Un morceau d'ordonnancement : [start, end) à vitesse constante."""

    start: Fraction
    end: Fraction
    speed: Fraction
    job: int | None

    @property
    def energy(self) -> Fraction:
        return (self.end - self.start) * self.speed**2


def total_work(jobs: list[Job]) -> Fraction:
    """Travail total d'une liste de tâches."""
    return sum((job.work for job in jobs), Fraction(0))


def contained(jobs: list[Job], a: Fraction, b: Fraction) -> list[Job]:
    """Tâches entièrement contenues dans l'intervalle [a, b]."""
    return [job for job in jobs if a <= job.release and job.deadline <= b]


def load(jobs: list[Job], a: Fraction, b: Fraction) -> Fraction:
    """Charge de [a, b] : travail des tâches entièrement contenues dans [a, b]."""
    return total_work(contained(jobs, a, b))


def density(jobs: list[Job], a: Fraction, b: Fraction) -> Fraction:
    """Densité de [a, b] : charge / longueur. Vaut 0 pour un intervalle vide."""
    a, b = Fraction(a), Fraction(b)
    if b <= a:
        return Fraction(0)
    return load(jobs, a, b) / (b - a)


def critical_interval(jobs: list[Job]) -> tuple[Fraction, Fraction]:
    """Intervalle [a, b] de densité maximale.

    Seuls les intervalles dont les deux bornes sont des dates remarquables peuvent être
    critiques. En cas d'égalité, on garde le premier trouvé (le plus à gauche).
    """
    points = sorted({job.release for job in jobs} | {job.deadline for job in jobs})
    # Intervalle dégénéré par défaut : il couvre le cas où il ne reste qu'une seule date
    # (toutes les tâches restantes ont r = d et w = 0, il n'y a alors plus rien à faire).
    best = (points[0], points[0])
    best_density = Fraction(-1)

    for i, a in enumerate(points):
        for b in points[i + 1 :]:
            current = density(jobs, a, b)
            if current > best_density:
                best_density = current
                best = (a, b)

    return best


class TimeAxis:
    """Correspondance entre l'axe de temps courant (où tourne YDS) et l'axe d'origine.

    Après avoir traité un intervalle critique, YDS retire ce morceau de temps et recolle
    les deux bouts. On garde donc la liste des morceaux d'origine encore libres, dans
    l'ordre, pour replacer les segments calculés sur le vrai axe du temps.
    """

    def __init__(self, start: Fraction, end: Fraction) -> None:
        # L'axe courant commence toujours au premier instant de l'instance.
        self.origin = Fraction(start)
        self.pieces = [(Fraction(start), Fraction(end))]

    def map_range(self, a: Fraction, b: Fraction) -> list[tuple[Fraction, Fraction]]:
        """Traduit [a, b] (axe courant) en morceaux de l'axe d'origine.

        Un même morceau d'ordonnancement peut traverser un point de recollage : il faut
        alors le couper en deux, pour ne pas englober un intervalle de temps déjà traité.
        """
        a, b = Fraction(a), Fraction(b)
        result = []
        position = self.origin

        for start, end in self.pieces:
            piece_start = position
            piece_end = position + (end - start)
            position = piece_end

            left = max(a, piece_start)
            right = min(b, piece_end)
            if left < right:
                result.append((start + (left - piece_start), start + (right - piece_start)))

        return result

    def remove(self, a: Fraction, b: Fraction) -> None:
        """Retire [a, b] (coordonnées courantes) de l'axe."""
        kept = []
        position = self.origin

        for start, end in self.pieces:
            piece_start = position
            piece_end = position + (end - start)
            position = piece_end

            if piece_end <= a or piece_start >= b:
                kept.append((start, end))
                continue

            # On découpe le morceau en gardant ce qui est à gauche puis à droite de [a, b].
            if piece_start < a:
                left_end = min(a, piece_end)
                kept.append((start, start + (left_end - piece_start)))
            if piece_end > b:
                right_start = max(b, piece_start)
                kept.append((start + (right_start - piece_start), end))

        self.pieces = kept


def _compress(job: Job, a: Fraction, b: Fraction) -> Job:
    """Décale les dates d'une tâche quand l'intervalle [a, b] a été retiré."""
    shift = b - a

    def move(t: Fraction) -> Fraction:
        if t <= a:
            return t
        if t <= b:
            return a
        return t - shift

    return Job(job.id, move(job.release), move(job.deadline), job.work)


def check_instance(jobs: list[Job]) -> None:
    """Lève une ValueError si l'instance n'a **aucun** ordonnancement faisable possible.

    La vitesse n'étant pas bornée (décision D6 de `docs/spec.md`), une tâche peut toujours
    être exécutée dans sa fenêtre, même très vite : une densité supérieure à 1 est donc
    parfaitement légale. Le seul cas réellement impossible est une tâche qui devrait fournir
    du travail dans une fenêtre de longueur nulle, c'est-à-dire r = d avec w > 0.

    Une tâche avec r = d et w = 0 reste acceptée : elle ne demande aucun travail.
    """
    for job in jobs:
        if job.release == job.deadline and job.work > 0:
            raise ValueError(
                f"instance infaisable : la tâche {job.id} a une fenêtre de longueur nulle "
                f"[{job.release} ; {job.deadline}] et demande {job.work} de travail"
            )


def yds(jobs: list[Job]) -> list[Segment]:
    """Ordonnancement optimal au sens YDS.

    Lève une ValueError si l'instance est infaisable : mieux vaut un refus explicite qu'un
    ordonnancement incomplet rendu sans avertissement.
    """
    check_instance(jobs)
    if not jobs:
        return []

    remaining = list(jobs)
    segments: list[Segment] = []
    axis = TimeAxis(min(j.release for j in jobs), max(j.deadline for j in jobs))

    while remaining:
        a, b = critical_interval(remaining)
        group = contained(remaining, a, b)
        if not group:
            # Il ne reste que des tâches de travail nul : plus rien à ordonnancer.
            break

        # Sur l'intervalle critique, tout tourne à vitesse constante = sa densité.
        # Les tâches du groupe passent en EDF : la plus urgente d'abord, et on coupe dès
        # qu'une tâche encore plus urgente devient disponible.
        speed = density(remaining, a, b)
        work_left = {job.id: job.work for job in group}
        cursor = a

        while cursor < b:
            pending = [job for job in group if work_left[job.id] > 0]
            if not pending:
                break

            ready = [job for job in pending if job.release <= cursor]
            if not ready:
                cursor = min(job.release for job in pending)
                continue

            urgent = min(ready, key=lambda job: (job.deadline, job.release))
            finish = cursor + work_left[urgent.id] / speed
            # On ne coupe que si une tâche *plus urgente* arrive entre-temps.
            arrivals = [
                job.release
                for job in pending
                if job.release > cursor and job.deadline < urgent.deadline
            ]
            stop = min([finish, b] + arrivals)

            for start, end in axis.map_range(cursor, stop):
                segments.append(Segment(start, end, speed, urgent.id))

            work_left[urgent.id] -= (stop - cursor) * speed
            cursor = stop

        # On retire le groupe traité puis on compresse le temps.
        done = {job.id for job in group}
        remaining = [_compress(job, a, b) for job in remaining if job.id not in done]
        axis.remove(a, b)

    return segments


def energy(segments: list[Segment]) -> Fraction:
    """Énergie totale d'un ordonnancement."""
    return sum((seg.energy for seg in segments), Fraction(0))


def is_feasible(jobs: list[Job], segments: list[Segment]) -> bool:
    """Vérifie un ordonnancement : tout est exécuté, dans les fenêtres, sans chevauchement."""
    by_id = {job.id: job for job in jobs}
    ordered = sorted(segments, key=lambda s: s.start)

    # 1. Segments bien formés et qui ne se chevauchent pas.
    for seg in ordered:
        if seg.speed < 0 or seg.end < seg.start:
            return False
    for previous, current in zip(ordered, ordered[1:]):
        if current.start < previous.end:
            return False

    # 2. Chaque segment d'une tâche tombe dans sa fenêtre [release, deadline].
    for seg in ordered:
        if seg.job is None:
            continue
        job = by_id.get(seg.job)
        if job is None:
            # Segment attribué à une tâche qui n'existe pas : l'ordonnancement est faux.
            return False
        if seg.start < job.release or seg.end > job.deadline:
            return False

    # 3. Chaque tâche reçoit exactement le travail demandé.
    for job in jobs:
        done = sum(
            ((seg.end - seg.start) * seg.speed for seg in ordered if seg.job == job.id),
            Fraction(0),
        )
        if done != job.work:
            return False

    return True


if __name__ == "__main__":
    # Exemple jouet : deux tâches, résultat attendu énergie = 25/6.
    exemple = [
        Job(id=0, release=0, deadline=4, work=2),
        Job(id=1, release=2, deadline=6, work=3),
    ]

    resultat = yds(exemple)
    for seg in resultat:
        print(f"[{seg.start} ; {seg.end}]  vitesse {seg.speed}  tâche {seg.job}")

    total = energy(resultat)
    print(f"énergie = {total}  ≈ {float(total):.4f}")
    print(f"faisable : {is_feasible(exemple, resultat)}")
