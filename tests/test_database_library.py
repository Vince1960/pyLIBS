import sqlite3
import math
import unittest
from pathlib import Path
from types import MethodType, SimpleNamespace

from pyLIBS import (
    MainWindow,
    _limit_trace_results,
    _refresh_main_spectrum_plot,
    _visible_database_search_intervals,
)
from pylibs.core.models import AtomicLine, TemplateLine
from pylibs.db.libs_database import LibsDatabase


ROOT = Path(__file__).resolve().parents[1]


class DatabaseLibraryTests(unittest.TestCase):
    def test_trace_search_limit_caps_ranked_results(self):
        ranked_lines = [
            AtomicLine(float(index), "Pb", 1 if index % 2 else 2, inte=21 - index)
            for index in range(1, 41)
        ]
        matches = {id(line): {"wavelength": line.wavelen} for line in ranked_lines}

        for limit in (1, 5, 10, 20):
            with self.subTest(limit=limit):
                neutral, neutral_matches = _limit_trace_results(
                    ranked_lines, matches, limit, ions=[1]
                )
                singly_ionized, _ = _limit_trace_results(
                    ranked_lines, matches, limit, ions=[2]
                )
                both, both_matches = _limit_trace_results(
                    ranked_lines, matches, limit, ions=[1, 2]
                )
                self.assertEqual(len(neutral), limit)
                self.assertEqual({line.ion for line in neutral}, {1})
                self.assertEqual(len(singly_ionized), limit)
                self.assertEqual({line.ion for line in singly_ionized}, {2})
                self.assertEqual(len(both), limit * 2)
                self.assertEqual(
                    {ion: sum(line.ion == ion for line in both) for ion in (1, 2)},
                    {1: limit, 2: limit},
                )
                self.assertEqual(
                    set(neutral_matches), {id(line) for line in neutral}
                )
                self.assertEqual(set(both_matches), {id(line) for line in both})

    def test_database_trace_intervals_follow_visible_zoom(self):
        self.assertEqual(
            _visible_database_search_intervals(
                (350.0, 400.0), [(300.0, 375.0), (390.0, 450.0)]
            ),
            [(350.0, 375.0), (390.0, 400.0)],
        )

    def test_trace_plot_refresh_is_synchronous_before_window_return(self):
        events = []

        class Canvas:
            def draw(self):
                events.append("draw")

        class App:
            ax = object()
            canvas = Canvas()

            def update_idletasks(self):
                events.append("idle")

        self.assertTrue(_refresh_main_spectrum_plot(App()))
        self.assertEqual(events, ["draw", "idle"])

    def test_historical_library_remains_available(self):
        database = LibsDatabase(str(ROOT / "LIBS.db")).connect()
        try:
            self.assertEqual(database.display_name(), "LIBS++ historical")
            self.assertIn("Cu", database.element_tables())
        finally:
            database.close()

    def test_nist_library_metadata_and_counts(self):
        path = ROOT / "LIBS_NIST_5_12.db"
        database = LibsDatabase(str(path)).connect()
        try:
            info = database.database_info()
            self.assertEqual(info["version"], "5.12")
            self.assertEqual(info["wavelength_unit"], "angstrom")
            line = database.search_lines(
                3247.54, search_range=0.2, table="Cu", element="Cu", ion=1, limit=1
            )[0]
            self.assertAlmostEqual(line.wavelen, 3247.54, places=2)
            self.assertGreater(line.aki, 0.0)
            self.assertGreater(database.partition_function("Cu", 1, 10000), 0.0)
        finally:
            database.close()
        connection = sqlite3.connect(path)
        try:
            total = sum(
                connection.execute(f'SELECT COUNT(*) FROM "{row[0]}"').fetchone()[0]
                for row in connection.execute("SELECT specie FROM Elementi")
            )
            self.assertEqual(total, 40858)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM Datalibs").fetchone()[0], 24662)
        finally:
            connection.close()

    def test_nist_partition_function_uses_levels_above_legacy_grid(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            self.assertIn("livelli", database.tables())
            cu_i_19000 = database.partition_function("Cu", 1, 19000.0)
            cu_ii_19000 = database.partition_function("Cu", 2, 19000.0)
            self.assertAlmostEqual(cu_i_19000, 20.0712, places=3)
            self.assertAlmostEqual(cu_ii_19000, 4.9055, places=3)
            self.assertGreater(
                database.partition_function("Cu", 1, 21000.0),
                cu_i_19000,
            )
        finally:
            database.close()

    def test_partition_function_matches_direct_level_sum(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            temperature = 20722.0
            rows = database.conn.execute(
                "SELECT Ei, gi FROM livelli WHERE element='Al' AND CAST(ion AS INTEGER)=1"
            ).fetchall()
            expected = math.fsum(
                float(row["gi"])
                * math.exp(-1.4387768775039338 * float(row["Ei"]) / temperature)
                for row in rows
            )
            self.assertAlmostEqual(
                database.partition_function("Al", 1, temperature),
                expected,
                places=12,
            )
        finally:
            database.close()

    def test_nist_trace_accepts_nanometers_and_returns_nanometers(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.trace_lines(
                "Pb",
                290.0,
                487.0,
                ions=[1],
                max_lines=20,
                wavelength_unit="nm",
            )
        finally:
            database.close()

        wavelengths = [line.wavelen for line in lines]
        self.assertTrue(any(abs(value - 368.34624) < 0.001 for value in wavelengths))
        self.assertTrue(all(290.0 <= value <= 487.0 for value in wavelengths))

    def test_complete_element_source_returns_every_transition_in_interval(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.all_element_lines(
                "Pb",
                367.0,
                369.0,
                ions=[1],
                wavelength_unit="nm",
            )
        finally:
            database.close()

        self.assertTrue(lines)
        self.assertTrue(any(abs(line.wavelen - 368.34624) < 0.001 for line in lines))
        self.assertTrue(all(line.specie == "Pb" and line.ion == 1 for line in lines))
        self.assertTrue(all(367.0 <= line.wavelen <= 369.0 for line in lines))
        self.assertEqual(len(lines), len({round(line.wavelen, 9) for line in lines}))

    def test_complete_element_source_all_includes_every_available_ion_stage(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.all_element_lines(
                "Pb",
                140.0,
                370.0,
                ions=None,
                wavelength_unit="nm",
            )
        finally:
            database.close()

        self.assertTrue(lines)
        self.assertEqual({line.ion for line in lines}, {1, 2})

    def test_complete_calcium_source_preserves_strong_line_ranking(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.all_element_lines(
                "Ca",
                390.0,
                400.0,
                ions=[2],
                wavelength_unit="nm",
            )
        finally:
            database.close()

        ranked = sorted(lines, key=lambda line: line.inte, reverse=True)
        self.assertGreaterEqual(len(ranked), 2)
        self.assertAlmostEqual(ranked[0].wavelen, 393.365991, places=5)
        self.assertAlmostEqual(ranked[1].wavelen, 396.846997, places=5)
        self.assertEqual([ranked[0].inte, ranked[1].inte], [230.0, 220.0])

    def test_nist_nm_search_enriches_the_same_lead_transition(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            line = database.search_lines(
                368.34624,
                search_range=0.01,
                table="Datalibs",
                element="Pb",
                ion=1,
                limit=1,
                wavelength_unit="nm",
            )[0]
            enriched = database.enrich_line_from_element_table(
                line,
                tolerance=0.005,
                wavelength_unit="nm",
            )
        finally:
            database.close()

        self.assertAlmostEqual(enriched.wavelen, 368.34624, places=3)
        self.assertEqual(enriched.specie, "Pb")
        self.assertEqual(enriched.ion, 1)
        self.assertGreater(enriched.aki, 0.0)
        self.assertGreater(enriched.ek, 0.0)

    def test_nist_aki_is_returned_in_physical_inverse_seconds(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            line = database.search_lines(
                313.411,
                search_range=0.01,
                table="Ni",
                element="Ni",
                ion=1,
                limit=1,
                wavelength_unit="nm",
            )[0]
        finally:
            database.close()

        self.assertAlmostEqual(line.wavelen, 313.4107, places=3)
        self.assertAlmostEqual(line.aki, 7.3e7, delta=1.0e5)
        self.assertAlmostEqual(line.aki * line.gk, 3.65e8, delta=1.0e6)

    def test_historical_aki_uses_the_same_libs_plus_scale(self):
        database = LibsDatabase(str(ROOT / "LIBS.db")).connect()
        try:
            line = database.search_lines(
                3247.54,
                search_range=0.2,
                table="Cu",
                element="Cu",
                ion=1,
                limit=1,
            )[0]
        finally:
            database.close()

        self.assertGreater(line.aki, 1.0e5)

    def test_selected_line_matching_does_not_add_unselected_lead_lines(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.match_selected_lines(
                "Pb",
                [313.411, 368.34625, 405.78067],
                tolerance=0.02,
                ions=[1, 2],
                wavelength_unit="nm",
            )
        finally:
            database.close()

        wavelengths = [line.wavelen for line in lines]
        self.assertEqual(len(wavelengths), 2)
        self.assertTrue(any(abs(value - 368.34624) < 0.001 for value in wavelengths))
        self.assertTrue(any(abs(value - 405.78066) < 0.001 for value in wavelengths))
        self.assertFalse(any(abs(value - 363.95676) < 0.001 for value in wavelengths))

    def test_selected_cadmium_wavelength_matches_only_the_nearest_ion_stage(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            lines = database.match_selected_lines(
                "Cd",
                [340.36521],
                tolerance=0.1,
                ions=[1, 2],
                wavelength_unit="nm",
            )
        finally:
            database.close()

        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0].ion, 1)
        self.assertAlmostEqual(lines[0].wavelen, 340.36521, places=4)

    def test_enrichment_never_changes_an_already_known_ion_stage(self):
        database = LibsDatabase(str(ROOT / "LIBS_NIST_5_12.db")).connect()
        try:
            original = AtomicLine(340.4221924, "Cd", 1)
            enriched = database.enrich_line_from_element_table(
                original,
                tolerance=0.001,
                wavelength_unit="nm",
            )
        finally:
            database.close()

        self.assertIs(enriched, original)
        self.assertEqual(enriched.ion, 1)

    def test_template_enrichment_uses_selected_nist_wavelength_before_fit_center(self):
        database_path = ROOT / "LIBS_NIST_5_12.db"
        database = LibsDatabase(str(database_path)).connect()
        app = SimpleNamespace(
            libs_db=database,
            options=SimpleNamespace(
                libs_db_file=str(database_path),
                search_range=1.0,
            ),
            wavelength_unit="nm",
            current_wavelength_unit_label=lambda: "nm",
        )
        app.copy_atomic_line_to_template_line = MethodType(
            MainWindow.copy_atomic_line_to_template_line,
            app,
        )
        line = TemplateLine(
            wavelen=340.36521,
            fitwavelen=340.4221924,
            specie="Cd",
            ion=1,
        )
        try:
            enriched = MainWindow.enrich_identified_template_line(
                app,
                line,
                tolerance=1.0,
            )
        finally:
            database.close()

        self.assertTrue(enriched)
        self.assertEqual(line.ion, 1)
        self.assertAlmostEqual(line.asswavelen, 340.36521, places=4)


if __name__ == "__main__":
    unittest.main()
