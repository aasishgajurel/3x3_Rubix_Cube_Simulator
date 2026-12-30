import unittest

from cube import FACES, RubiksCube, face_move


class CubeTests(unittest.TestCase):
    def test_new_cube_is_solved(self):
        cube = RubiksCube()
        self.assertTrue(cube.is_solved())

    def test_four_same_moves_restore_cube(self):
        for face in FACES:
            cube = RubiksCube()
            move = face_move(face)
            for _ in range(4):
                cube.apply(move)
            self.assertTrue(cube.is_solved(), face)

    def test_move_and_reverse_restore_cube(self):
        for face in FACES:
            cube = RubiksCube()
            cube.apply(face_move(face))
            cube.apply(face_move(face, reverse=True))
            self.assertTrue(cube.is_solved(), face)

    def test_scramble_changes_cube(self):
        cube = RubiksCube()
        for face in ("R", "U", "F", "L", "D"):
            cube.apply(face_move(face))
        self.assertFalse(cube.is_solved())


if __name__ == "__main__":
    unittest.main()
