"""this module handles interactions with the mathsat solver"""

from collections.abc import Iterable
from typing import cast

import mathsat
from pysmt.fnode import FNode
from pysmt.shortcuts import Solver
from pysmt.solvers.msat import MSatConverter

from tlemma_enum.solvers.mathsat_utils import (
    MSAT_TOTAL_ENUM_OPTIONS,
    allsat_callback_count,
    allsat_callback_store,
)
from tlemma_enum.solvers.solver import SMTEnumerator
from tlemma_enum.util.pysmt import SuspendTypeChecking


class MathSATTotalEnumerator(SMTEnumerator):
    """A wrapper for the mathsat T-solver"""

    def __init__(
        self,
        computation_logger: dict[str, object] | None = None,
    ) -> None:
        super().__init__(computation_logger)
        solver_options_dict = MSAT_TOTAL_ENUM_OPTIONS
        self._solver = Solver("msat", solver_options=solver_options_dict)
        self._converter = cast(MSatConverter, self._solver.converter)
        self.reset()

    def reset(self):
        """Resets the internal state of the solver"""
        self._solver.reset_assertions()
        self._tlemmas = []
        self._models = []
        self._models_count = 0

    def check_all_sat(self, phi: FNode, atoms: list[FNode] | None = None, store_models: bool = False) -> bool:
        self.check_supports(phi)
        self.reset()

        atoms = list(phi.get_atoms()) if atoms is None else atoms
        self.atoms = atoms

        msat_env = self._solver.msat_env()

        if not (is_sat := self._solver.is_sat(phi)) or not atoms:
            self._tlemmas = [self._converter.back(lemma) for lemma in mathsat.msat_get_theory_lemmas(msat_env)]
            return is_sat

        self._solver.add_assertion(phi)

        with self._stats.track_time("AllSMT time"):
            if store_models:
                models: list[list[mathsat.msat_term]] = []
                mathsat.msat_all_sat(
                    msat_env,
                    self.get_converted_atoms(atoms),
                    callback=lambda model: allsat_callback_store(model, models),
                )
                self._models_count = len(models)
                with SuspendTypeChecking():
                    self._models = [[self._converter.back(lit) for lit in model] for model in models]
            else:
                models_count_l = [0]
                mathsat.msat_all_sat(
                    msat_env,
                    self.get_converted_atoms(atoms),
                    callback=lambda _: allsat_callback_count(models_count_l),
                )
                self._models_count = models_count_l[0]
                self._models = []

        with SuspendTypeChecking(), self._stats.track_time("Lemmas conversion time"):
            self._tlemmas = [self._converter.back(lemma) for lemma in mathsat.msat_get_theory_lemmas(msat_env)]

        if self._models_count == 0:
            return False

        self._stats.log("Total models", self._models_count)
        self._stats.log("Lemmas", len(self._tlemmas))

        return True

    def get_theory_lemmas(self) -> list[FNode]:
        """Returns the theory lemmas found during the All-SAT computation"""
        return self._tlemmas

    def get_models(self) -> list[list[FNode]]:
        """Returns the models found during the All-SAT computation"""
        return self._models

    def get_models_count(self) -> int:
        """Returns the models found during the All-SAT computation"""
        return self._models_count

    def get_converter(self) -> MSatConverter:
        """Returns the converter used for the normalization of T-atoms"""
        return self._converter

    def get_converted_atoms(self, atoms: Iterable[FNode]) -> list[mathsat.msat_term]:
        """Returns a list of normalized atoms

        Args:
            atoms (Iterable[FNode]): a list of pysmt atoms

        Returns:
            list[FNode]: a list of normalized atoms
        """
        return [self._converter.convert(a) for a in atoms]
