# team_trends.py
import pandas as pd
import matplotlib.pyplot as plt

matches = pd.read_csv('matches.csv')

win_count = matches['winner'].value_counts()
match_count = matches['team1'].value_counts() + matches['team2'].value_counts()

win_percentage = (win_count / match_count) * 100
win_percentage = win_percentage.sort_values(ascending=False)

print("Team Win Percentages (Ranked from 1):")
for i, (team, percentage) in enumerate(win_percentage.items(), 1):
    print(f"{i}. {team}: {percentage:.2f}%")

# Create a DataFrame with 1-based ranking
team_rankings = pd.DataFrame({
    'Rank': range(1, len(win_percentage) + 1),
    'Team': win_percentage.index,
    'Win Percentage': win_percentage.values
})

print("\nTeam Rankings Table:")
print(team_rankings.to_string(index=False))

win_percentage.plot(kind='bar', title='IPL Team Win Percentage (Ranked from 1)')
plt.ylabel("Win %")
plt.xlabel("Teams")
plt.xticks(range(len(win_percentage)), [f"{i+1}. {team}" for i, team in enumerate(win_percentage.index)], rotation=45)
plt.tight_layout()
plt.show()
