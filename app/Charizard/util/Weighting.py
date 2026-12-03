from dataclasses import dataclass


@dataclass(frozen=True)
class ScoringWeights:
    first_choice: int = 200
    second_choice: int = 100
    other_choice: int = 10
    gpa_above_or_equal_3_5: int = 1000
    english_level_1: int = 100
    english_level_2: int = 1
    phd_degree: int = 10000
    previous_ta_for_course: int = 10000
    course_taken_at_tamu: int = 1000
    professor_preference: int = 10000
    professor_preference_second_choice: int = 9000
    professor_preference_third_choice: int = 8500
    professor_preference_fourth_choice: int = 8000
    all_prerequisites_at_tamu: int = 1000
    all_prerequisites_anywhere: int = 100


DEFAULT_SCORING_WEIGHTS = ScoringWeights()


class Weights:
    INFINITY = 100000
    NINFINITY = -INFINITY
    NO_EFFECT = 0

