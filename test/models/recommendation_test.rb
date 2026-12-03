# frozen_string_literal: true

require "test_helper"

class RecommendationTest < ActiveSupport::TestCase
  test "new recommendations default to second choice" do
    recommendation = Recommendation.new

    assert_equal 2, recommendation.choice_rank
  end

  test "choice rank must be between first and fourth" do
    recommendation = Recommendation.new(
      email: "faculty@tamu.edu",
      name: "Faculty",
      selectionsTA: "Student (student@tamu.edu)",
      course: "CSCE 121",
      feedback: "I want to work with this student",
      choice_rank: 5
    )

    assert_not recommendation.valid?
    assert_includes recommendation.errors[:choice_rank], "is not included in the list"
  end
end
