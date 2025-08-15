# Analytics Module for IPL Match Predictor
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class IPLAnalytics:
    def __init__(self):
        self.color_palette = px.colors.qualitative.Set3
        
    def create_team_performance_dashboard(self, team_stats, matches_df):
        """Create comprehensive team performance dashboard"""
        try:
            # Team win rates comparison
            teams = list(team_stats.keys())
            win_rates = [team_stats[team]['win_rate'] for team in teams]
            total_matches = [team_stats[team]['total_matches'] for team in teams]
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Team Win Rates', 'Total Matches Played', 
                              'Recent Form Analysis', 'Venue Performance Heatmap'),
                specs=[[{"type": "bar"}, {"type": "bar"}],
                       [{"type": "scatter"}, {"type": "heatmap"}]]
            )
            
            # Win rates bar chart
            fig.add_trace(
                go.Bar(x=teams, y=win_rates, name='Win Rate (%)', 
                      marker_color=win_rates, colorscale='RdYlGn'),
                row=1, col=1
            )
            
            # Total matches bar chart
            fig.add_trace(
                go.Bar(x=teams, y=total_matches, name='Total Matches',
                      marker_color='#4ECDC4'),
                row=1, col=2
            )
            
            # Recent form scatter plot
            recent_forms = [team_stats[team]['recent_form'] for team in teams]
            fig.add_trace(
                go.Scatter(x=win_rates, y=recent_forms, mode='markers+text',
                          text=teams, textposition='middle right',
                          marker=dict(size=10, color=recent_forms, colorscale='RdYlGn'),
                          name='Recent Form vs Overall'),
                row=2, col=1
            )
            
            # Venue performance heatmap
            venue_data = []
            for team in teams:
                venue_perf = []
                for venue in list(team_stats[teams[0]]['venue_performance'].keys())[:10]:  # Top 10 venues
                    perf = team_stats[team]['venue_performance'].get(venue, 0)
                    venue_perf.append(perf)
                venue_data.append(venue_perf)
            
            venue_names = list(team_stats[teams[0]]['venue_performance'].keys())[:10]
            fig.add_trace(
                go.Heatmap(z=venue_data, x=venue_names, y=teams,
                          colorscale='RdYlGn', name='Venue Performance'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, title_text="Team Performance Dashboard")
            return fig
            
        except Exception as e:
            print(f"Error creating team dashboard: {e}")
            return None
    
    def create_player_performance_dashboard(self, player_stats):
        """Create player performance dashboard"""
        try:
            if not player_stats or 'batsmen' not in player_stats or 'bowlers' not in player_stats:
                return None
            
            batsmen = player_stats['batsmen']
            bowlers = player_stats['bowlers']
            
            # Top batsmen by runs
            top_batsmen = batsmen.nlargest(10, 'total_runs')
            
            # Top bowlers by wickets
            top_bowlers = bowlers.nlargest(10, 'wickets')
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Top 10 Batsmen by Runs', 'Top 10 Bowlers by Wickets',
                              'Batting Averages', 'Bowling Economy Rates'),
                specs=[[{"type": "bar"}, {"type": "bar"}],
                       [{"type": "scatter"}, {"type": "scatter"}]]
            )
            
            # Top batsmen
            fig.add_trace(
                go.Bar(x=top_batsmen.index, y=top_batsmen['total_runs'],
                      name='Total Runs', marker_color='#FF6B6B'),
                row=1, col=1
            )
            
            # Top bowlers
            fig.add_trace(
                go.Bar(x=top_bowlers.index, y=top_bowlers['wickets'],
                      name='Total Wickets', marker_color='#4ECDC4'),
                row=1, col=2
            )
            
            # Batting averages scatter
            fig.add_trace(
                go.Scatter(x=top_batsmen['batting_average'], y=top_batsmen['strike_rate'],
                          mode='markers+text', text=top_batsmen.index,
                          textposition='middle right',
                          marker=dict(size=10, color=top_batsmen['total_runs'], colorscale='Viridis'),
                          name='Batting Performance'),
                row=2, col=1
            )
            
            # Bowling economy scatter
            fig.add_trace(
                go.Scatter(x=top_bowlers['economy_rate'], y=top_bowlers['wickets'],
                          mode='markers+text', text=top_bowlers.index,
                          textposition='middle right',
                          marker=dict(size=10, color=top_bowlers['wickets'], colorscale='Plasma'),
                          name='Bowling Performance'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, title_text="Player Performance Dashboard")
            return fig
            
        except Exception as e:
            print(f"Error creating player dashboard: {e}")
            return None
    
    def create_venue_analysis(self, venue_stats, matches_df):
        """Create venue performance analysis"""
        try:
            venues = list(venue_stats.keys())
            
            # Venue match counts
            venue_counts = [venue_stats[venue]['total_matches'] for venue in venues]
            
            # Bat first win rates
            bat_first_rates = [venue_stats[venue]['bat_first_win_rate'] for venue in venues]
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Venue Match Counts', 'Bat First Win Rates',
                              'Venue Performance Distribution', 'Team Performance at Venues'),
                specs=[[{"type": "bar"}, {"type": "bar"}],
                       [{"type": "box"}, {"type": "heatmap"}]]
            )
            
            # Match counts
            fig.add_trace(
                go.Bar(x=venues, y=venue_counts, name='Match Count',
                      marker_color=venue_counts, colorscale='Viridis'),
                row=1, col=1
            )
            
            # Bat first win rates
            fig.add_trace(
                go.Bar(x=venues, y=bat_first_rates, name='Bat First Win Rate (%)',
                      marker_color=bat_first_rates, colorscale='RdYlGn'),
                row=1, col=2
            )
            
            # Performance distribution
            all_performances = []
            for venue in venues:
                performances = list(venue_stats[venue]['team_performance'].values())
                all_performances.extend(performances)
            
            fig.add_trace(
                go.Box(y=all_performances, name='Performance Distribution',
                      marker_color="#65B992"),
                row=2, col=1
            )
            
            # Team performance heatmap
            teams = list(set(matches_df['team1'].unique()) | set(matches_df['team2'].unique()))
            team_venue_matrix = []
            
            for team in teams:
                team_perf = []
                for venue in venues[:10]:  # Top 10 venues
                    perf = venue_stats[venue]['team_performance'].get(team, 0)
                    team_perf.append(perf)
                team_venue_matrix.append(team_perf)
            
            fig.add_trace(
                go.Heatmap(z=team_venue_matrix, x=venues[:10], y=teams,
                          colorscale='RdYlGn', name='Team-Venue Performance'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, title_text="Venue Performance Analysis")
            return fig
            
        except Exception as e:
            print(f"Error creating venue analysis: {e}")
            return None
    
    def create_trend_analysis(self, matches_df):
        """Create historical trend analysis"""
        try:
            # Season-wise trends
            season_stats = matches_df.groupby('season').agg({
                'winner': 'count',
                'toss_winner': lambda x: (x == matches_df.loc[x.index, 'winner']).sum()
            }).reset_index()
            season_stats.columns = ['season', 'total_matches', 'toss_winner_wins']
            season_stats['toss_win_rate'] = (season_stats['toss_winner_wins'] / season_stats['total_matches'] * 100)
            
            # Monthly trends
            matches_df['month'] = pd.to_datetime(matches_df['date']).dt.month
            month_stats = matches_df.groupby('month').agg({
                'winner': 'count',
                'toss_decision': lambda x: (x == 'bat').sum()
            }).reset_index()
            month_stats.columns = ['month', 'total_matches', 'bat_first_count']
            month_stats['bat_first_rate'] = (month_stats['bat_first_count'] / month_stats['total_matches'] * 100)
            
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Season-wise Match Counts', 'Toss Impact Over Seasons',
                              'Monthly Match Distribution', 'Bat First Preference by Month'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # Season trends
            fig.add_trace(
                go.Scatter(x=season_stats['season'], y=season_stats['total_matches'],
                          mode='lines+markers', name='Total Matches',
                          line=dict(color='#FF6B6B', width=3)),
                row=1, col=1
            )
            
            # Toss impact
            fig.add_trace(
                go.Scatter(x=season_stats['season'], y=season_stats['toss_win_rate'],
                          mode='lines+markers', name='Toss Winner Win Rate (%)',
                          line=dict(color='#4ECDC4', width=3)),
                row=1, col=2
            )
            
            # Monthly distribution
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            month_stats['month_name'] = month_stats['month'].map(lambda x: month_names[x-1] if x <= 12 else 'Unknown')
            
            fig.add_trace(
                go.Bar(x=month_stats['month_name'], y=month_stats['total_matches'],
                      name='Matches by Month', marker_color='#96CEB4'),
                row=2, col=1
            )
            
            # Bat first preference
            fig.add_trace(
                go.Bar(x=month_stats['month_name'], y=month_stats['bat_first_rate'],
                      name='Bat First Rate (%)', marker_color='#45B7D1'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, title_text="Historical Trend Analysis")
            return fig
            
        except Exception as e:
            print(f"Error creating trend analysis: {e}")
            return None
    
    def create_head_to_head_analysis(self, matches_df):
        """Create head-to-head analysis between teams"""
        try:
            # Calculate H2H statistics
            h2h_data = []
            teams = sorted(list(set(matches_df['team1'].unique()) | set(matches_df['team2'].unique())))
            
            for i, team1 in enumerate(teams):
                for j, team2 in enumerate(teams):
                    if i != j:
                        # Matches between these teams
                        team1_vs_team2 = matches_df[
                            ((matches_df['team1'] == team1) & (matches_df['team2'] == team2)) |
                            ((matches_df['team1'] == team2) & (matches_df['team2'] == team1))
                        ]
                        
                        if len(team1_vs_team2) > 0:
                            team1_wins = len(team1_vs_team2[team1_vs_team2['winner'] == team1])
                            total_matches = len(team1_vs_team2)
                            win_rate = (team1_wins / total_matches * 100) if total_matches > 0 else 0
                            
                            h2h_data.append({
                                'team1': team1,
                                'team2': team2,
                                'team1_wins': team1_wins,
                                'team2_wins': total_matches - team1_wins,
                                'total_matches': total_matches,
                                'team1_win_rate': win_rate,
                                'team2_win_rate': 100 - win_rate
                            })
            
            h2h_df = pd.DataFrame(h2h_data)
            
            # Create heatmap
            pivot_data = h2h_df.pivot(index='team1', columns='team2', values='team1_win_rate')
            
            fig = go.Figure(data=go.Heatmap(
                z=pivot_data.values,
                x=pivot_data.columns,
                y=pivot_data.index,
                colorscale='RdYlGn',
                zmid=50,
                text=pivot_data.values.round(1),
                texttemplate="%{text}%",
                textfont={"size": 10}
            ))
            
            fig.update_layout(
                title="Head-to-Head Win Rates (%)",
                xaxis_title="Team 2",
                yaxis_title="Team 1",
                height=600
            )
            
            return fig
            
        except Exception as e:
            print(f"Error creating H2H analysis: {e}")
            return None
    
    def create_prediction_confidence_chart(self, prediction_results):
        """Create prediction confidence visualization"""
        try:
            if not prediction_results:
                return None
            
            # Extract confidence levels and outcomes
            confidences = [result.get('confidence', 0.5) for result in prediction_results]
            outcomes = [result.get('correct', True) for result in prediction_results]
            
            # Create confidence distribution
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=('Prediction Confidence Distribution', 'Confidence vs Accuracy'),
                specs=[[{"type": "histogram"}, {"type": "scatter"}]]
            )
            
            # Confidence histogram
            fig.add_trace(
                go.Histogram(x=confidences, nbinsx=20, name='Confidence Distribution',
                           marker_color='#4ECDC4'),
                row=1, col=1
            )
            
            # Confidence vs accuracy scatter
            correct_predictions = [conf for conf, correct in zip(confidences, outcomes) if correct]
            incorrect_predictions = [conf for conf, correct in zip(confidences, outcomes) if not correct]
            
            fig.add_trace(
                go.Scatter(x=correct_predictions, y=[1]*len(correct_predictions),
                          mode='markers', name='Correct Predictions',
                          marker=dict(color='green', size=8)),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Scatter(x=incorrect_predictions, y=[0]*len(incorrect_predictions),
                          mode='markers', name='Incorrect Predictions',
                          marker=dict(color='red', size=8)),
                row=1, col=2
            )
            
            fig.update_layout(height=500, title_text="Prediction Confidence Analysis")
            return fig
            
        except Exception as e:
            print(f"Error creating confidence chart: {e}")
            return None

def create_quick_stats_cards(team_stats, matches_df):
    """Create quick statistics cards for dashboard"""
    try:
        total_matches = len(matches_df)
        total_teams = len(team_stats)
        
        # Calculate overall statistics
        total_venues = len(matches_df['venue'].unique())
        total_seasons = len(matches_df['season'].unique())
        
        # Toss statistics
        toss_winner_wins = len(matches_df[matches_df['toss_winner'] == matches_df['winner']])
        toss_win_rate = (toss_winner_wins / total_matches * 100) if total_matches > 0 else 0
        
        # Best performing team
        best_team = max(team_stats.items(), key=lambda x: x[1]['win_rate'])
        
        stats = {
            'Total Matches': total_matches,
            'Total Teams': total_teams,
            'Total Venues': total_venues,
            'Total Seasons': total_seasons,
            'Toss Win Rate': f"{toss_win_rate:.1f}%",
            'Best Team': f"{best_team[0]} ({best_team[1]['win_rate']:.1f}%)"
        }
        
        return stats
        
    except Exception as e:
        print(f"Error creating quick stats: {e}")
        return {}

if __name__ == "__main__":
    # Test the analytics module
    analytics = IPLAnalytics()
    print("IPL Analytics module loaded successfully!")
