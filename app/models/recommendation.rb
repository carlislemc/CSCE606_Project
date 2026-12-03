# frozen_string_literal: true

class Recommendation < ApplicationRecord
  CHOICE_RANKS = (1..4).to_a.freeze

  after_initialize :set_default_admin, if: :new_record?

  validates :email, presence: true
  validates :name, presence: true
  validates :selectionsTA, presence: true
  validates :course, presence: true
  validates :feedback, presence: true
  validates :choice_rank, inclusion: { in: CHOICE_RANKS }

  private

  def set_default_admin
    self.admin ||= false
  end
end
