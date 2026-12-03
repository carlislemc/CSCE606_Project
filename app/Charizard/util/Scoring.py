from models import Student, Course
from util.Weighting import DEFAULT_SCORING_WEIGHTS, ScoringWeights, Weights

# constants
MINIMUM_REQUIRED_HOURS = 3


# Compute score override for priority and deny list.
def score_based_on_priority_and_deny_list(
    student,
    course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
):
    student_email = student.email.lower().strip()
    if student_email in [email.lower().strip() for email in course.ta_deny_list]:
        return Weights.NINFINITY

    choice_rank = course.ta_preference_ranks.get(student_email)
    if choice_rank is not None:
        return {
            1: weights.professor_preference,
            2: weights.professor_preference_second_choice,
            3: weights.professor_preference_third_choice,
            4: weights.professor_preference_fourth_choice,
        }[choice_rank]

    if student_email in [email.lower().strip() for email in course.ta_priority_list]:
        return weights.professor_preference
    return Weights.NO_EFFECT
    

# compute course preference
def score_ranked_ta_preference(
    student: Student,
    course: Course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Computes Course preferences based on student input
    :param student: Student object that is used to take into account preferences
    :param course: Course object that holds course numbers to compare with student preferences
    :return: Configured weight based on the student's highest matching preference.
    """
    matching_positions = [
        student.ranked_ta_preference.index(course_number)
        for course_number in course.course_numbers
        if course_number in student.ranked_ta_preference
    ]
    pos_preference = min(matching_positions, default=-1)

    if pos_preference == 0:
        return weights.first_choice
    elif pos_preference == 1:
        return weights.second_choice
    elif pos_preference >= 2:
        return weights.other_choice
    return Weights.NO_EFFECT


def score_gpa(
    student: Student,
    _: Course = None,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determines a weight based on student GPA.
    :param student: Student obj that is used to get GPA
    :param _: unused Course obj added for compatibility with generic functions.
    :return: Configured weight if GPA is at least 3.5, otherwise no effect.
    """
    if student.gpa >= 3.5:
        return weights.gpa_above_or_equal_3_5
    return Weights.NO_EFFECT


def score_english_certification(
    student: Student,
    course: Course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determines a weight based on the student's English certification level. If Level 3,
    it determines if the course is being taught by the student's advisor.
    If it is, it returns infinity. If it is not, it returns negative infinity
    :param student: Student obj that is used to get English Certification
    :param course: Course obj to determine if the course is taught by advisor
    :return: Configured weight based on English certification and advisor status.
    """
    if student.english_certification_level == 1:
        return weights.english_level_1
    elif student.english_certification_level == 2:
        return weights.english_level_2
    else:
        if student.advisor_email != course.faculty_email:
            return Weights.NINFINITY
        if student.degree_type == Student.DegreeType.PHD:
            return Weights.INFINITY
        return Weights.NO_EFFECT


def score_degree_type(
    student: Student,
    _: Course = None,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determines degree type to ensure preference is given to Phd Students
    :param student: Student obj that is used to get Student degree type
    :param _: Unused Course obj for compatibility with generics
    :return: Configured PhD weight. Otherwise, return no effect.
    """
    if student.degree_type == Student.DegreeType.PHD:
        return weights.phd_degree
    return Weights.NO_EFFECT


def score_previous_ta_for_course(
    student: Student,
    course: Course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determines score based on if student previously TA'd for course.
    :param student: Student obj with courses the student has TA'd for
    :param course: Course obj that is used to compare with the courses the student has
    TA'd for
    :return: Configured experience weight, otherwise no effect.
    """
    for student_ta_course in student.courses_ta:
        if student_ta_course in course.course_numbers:
            return weights.previous_ta_for_course
    return Weights.NO_EFFECT


def score_courses_taken_at_tamu(
    student: Student,
    course: Course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determines score based on if student previously taken course at TAMU.
    :param student: Student obj with courses the student has taken
    :param course: Course obj that is used to compare with the courses the student has taken
    :return: Configured course-history weight, or no effect if the course was not taken.
    """
    for student_taken_course in student.courses_taken_tamu:
        if student_taken_course in course.course_numbers:
            return weights.course_taken_at_tamu
    return Weights.NO_EFFECT


def score_prereqs(
    student: Student,
    course: Course,
    weights: ScoringWeights = DEFAULT_SCORING_WEIGHTS
) -> int:
    """
    Determine if the student meets the prereqs for a given course.
    If they meet the prereqs with courses they've taken at TAMU alone, they get the highest weight for this function
    If they meet the prereqs with some combo of tamu courses and outside courses, they get the next highest weight
    Else the prereqs are not met, so they get no weight from this function
    :param student: Student
    :param course: Course
    :return: Weight as described above.
    """

    if not course.preferred_prerequisites:
        return Weights.NO_EFFECT

    is_taken = [False for _ in course.preferred_prerequisites]
    for i, prereq in enumerate(course.preferred_prerequisites):
        if prereq in student.courses_taken_tamu:
            is_taken[i] = True

    if all(is_taken):
        return weights.all_prerequisites_at_tamu

    # all satisfied
    for i, prereq in enumerate(course.preferred_prerequisites):
        if prereq in student.courses_taken_other_university:
            is_taken[i] = True
    if all(is_taken):
        return weights.all_prerequisites_anywhere
    # not all satisfied
    return Weights.NO_EFFECT


def is_instructor_and_ta_same(student: Student, course: Course) -> bool:
    """
    If the student under consideration is the instructor for the course, we want to avoid that matching
    This happens when Grad students also teach a class themselves. This helper function uses
    emails to determine if the TA under consideration is also the instructor for the course
    :param student: the student under consideration
    :param course: the course under consideration
    :return: True if student and course instructor are the same, false otherwise
    """

    return student.email == course.faculty_email


def is_below_enrollment_requirement(student: Student, _: Course) -> bool:
    """
    Check If the student under consideration is below the minimum required hours
    :param student: The student under consideration
    :param _: Course object. Kept for compatibility with generic functions that expect student,course params
    :return: True if the student fails to meet the minimum. False otherwise.
    """
    return student.hours_enrolled < MINIMUM_REQUIRED_HOURS


def is_avoidable_demotion(student: Student, _: Course) -> bool:
    """
    We consider a demotion avoidable if the applicant:
        - has enough hours to be considered for a TA role
        - has TA'd at least 1 course before

    If they've been employed as a TA before, we do not want to demote them to grader unless they don't meet the hours
    requirement to be a TA

    :param student: the student under consideration
    :param _: Course object. Kept for compatibility with generic functions that expect student,course params
    :return: True if the student's demotion is avoidable as described above, false otherwise.
    """

    return len(student.courses_ta) > 0 and student.hours_enrolled >= MINIMUM_REQUIRED_HOURS


def is_unqualified_for_wc_course(student: Student, course: Course) -> bool:
    """
    For Writing or Comms intensive courses, we require english level 1 or lower to be considered for a grading role
    :param student: the student under consideration
    :param course: the course under consideration
    :return: True if the course is a writing course, and the student is unqualified. False otherwise
    """

    return course.is_writing_or_comm_course and student.english_certification_level > 1
