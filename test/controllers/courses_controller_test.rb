# frozen_string_literal: true

require "test_helper"

class CoursesControllerTest < ActionDispatch::IntegrationTest
  test "admin can update course prerequisites after assignments exist" do
    admin_email = "course-admin@tamu.edu"
    Admin.create!(email: admin_email)
    course = Course.create!(
      course_name: "Data Structures",
      course_number: "221",
      section: "500",
      instructor: "Example Instructor",
      faculty_email: "instructor@tamu.edu",
      ta: 1,
      senior_grader: 0,
      grader: 0,
      pre_reqs: "121"
    )
    TaMatch.create!(
      course_number: course.course_number,
      section: course.section,
      ins_name: course.instructor,
      ins_email: course.faculty_email,
      stu_name: "Assigned Student",
      stu_email: "student@tamu.edu",
      uin: "123456789",
      assigned: true,
      confirm: false
    )

    auth = OmniAuth::AuthHash.new(
      info: {
        email: admin_email,
        name: "Course Admin"
      }
    )
    get "/auth/google_oauth2/callback", env: { "omniauth.auth" => auth }
    assert_redirected_to root_path

    get courses_url
    assert_response :success
    assert_select "tr[data-course-id='#{course.id}'] td[data-column='pre_reqs'][contenteditable='true']"

    patch course_url(course), params: { course: { pre_reqs: "121, 222" } }, as: :json

    assert_response :success
    assert_equal "121, 222", course.reload.pre_reqs
  end
end
