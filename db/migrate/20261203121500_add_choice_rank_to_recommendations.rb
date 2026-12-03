# frozen_string_literal: true

class AddChoiceRankToRecommendations < ActiveRecord::Migration[7.2]
  def change
    add_column :recommendations, :choice_rank, :integer, default: 2, null: false
  end
end
