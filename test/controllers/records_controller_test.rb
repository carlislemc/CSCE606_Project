# frozen_string_literal: true

require "test_helper"
require "csv"

class RecordsControllerTest < ActionDispatch::IntegrationTest
  test "should get index" do
    get records_index_url
    assert_response :success
  end

  test "exports degree and advisor for ta matches" do
    admin_email = "export-admin@tamu.edu"
    Admin.create!(email: admin_email)
    Applicant.insert!({
      email: "export-student@tamu.edu",
      name: "Export Student",
      degree: "PhD",
      advisor: "Example Advisor (advisor@tamu.edu)",
      uin: 123456789,
      created_at: Time.current,
      updated_at: Time.current
    })
    TaMatch.create!(
      course_number: "121",
      section: "500",
      ins_name: "Example Instructor",
      ins_email: "instructor@tamu.edu",
      stu_name: "Export Student",
      stu_email: "export-student@tamu.edu",
      uin: "987654321",
      assigned: true,
      confirm: true
    )

    auth = OmniAuth::AuthHash.new(
      info: {
        email: admin_email,
        name: "Export Admin"
      }
    )
    get "/auth/google_oauth2/callback", env: { "omniauth.auth" => auth }
    assert_redirected_to root_path

    get export_records_url(table: "ta_matches")

    assert_response :success
    rows = CSV.parse(response.body, headers: true)
    assert_includes rows.headers, "degree"
    assert_includes rows.headers, "advisor"

    exported_record = rows.find { |row| row["stu_email"] == "export-student@tamu.edu" }
    assert_not_nil exported_record
    assert_equal "PhD", exported_record["degree"]
    assert_equal "Example Advisor (advisor@tamu.edu)", exported_record["advisor"]
  end
end
