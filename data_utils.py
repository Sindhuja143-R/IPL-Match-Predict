# Data Utilities for IPL Match Predictor
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class DataManager:
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 3600  # 1 hour
        
    def load_data(self):
        """Load all available data files"""
        try:
            matches = pd.read_csv('matches.csv')
            deliveries = pd.read_csv('deliveries.csv')
            
            print(f"Loaded {len(matches)} matches and {len(deliveries)} deliveries")
            return matches, deliveries
        except Exception as e:
            print(f"Error loading data: {e}")
            return None, None
    
    def clean_data(self, matches, deliveries):
        """Clean and preprocess data"""
        try:
            # Clean matches data
            matches_clean = matches.copy()
            matches_clean['date'] = pd.to_datetime(matches_clean['date'], errors='coerce')
            matches_clean['season'] = pd.to_numeric(matches_clean['season'], errors='coerce')
            
            # Remove rows with missing critical data
            matches_clean = matches_clean.dropna(subset=['team1', 'team2', 'winner', 'venue'])
            
            # Clean deliveries data
            deliveries_clean = deliveries.copy()
            deliveries_clean['match_id'] = pd.to_numeric(deliveries_clean['match_id'], errors='coerce')
            deliveries_clean = deliveries_clean.dropna(subset=['match_id', 'batting_team', 'bowling_team'])
            
            print(f"Cleaned data: {len(matches_clean)} matches, {len(deliveries_clean)} deliveries")
            return matches_clean, deliveries_clean
            
        except Exception as e:
            print(f"Error cleaning data: {e}")
            return matches, deliveries
    
    def get_team_statistics(self, matches, deliveries):
        """Calculate comprehensive team statistics"""
        try:
            team_stats = {}
            
            for team in set(matches['team1'].unique()) | set(matches['team2'].unique()):
                # Basic stats
                team_matches = matches[(matches['team1'] == team) | (matches['team2'] == team)]
                team_wins = len(team_matches[team_matches['winner'] == team])
                win_rate = (team_wins / len(team_matches) * 100) if len(team_matches) > 0 else 0
                
                # Venue performance
                venue_performance = {}
                for venue in team_matches['venue'].unique():
                    venue_matches = team_matches[team_matches['venue'] == venue]
                    venue_wins = len(venue_matches[venue_matches['winner'] == team])
                    venue_rate = (venue_wins / len(venue_matches) * 100) if len(venue_matches) > 0 else 0
                    venue_performance[venue] = venue_rate
                
                # Toss performance
                toss_matches = team_matches[team_matches['toss_winner'] == team]
                toss_wins = len(toss_matches[toss_matches['winner'] == team])
                toss_win_rate = (toss_wins / len(toss_matches) * 100) if len(toss_matches) > 0 else 0
                
                # Recent form (last 10 matches)
                recent_matches = team_matches.sort_values('date').tail(10)
                recent_wins = len(recent_matches[recent_matches['winner'] == team])
                recent_form = (recent_wins / len(recent_matches) * 100) if len(recent_matches) > 0 else 0
                
                team_stats[team] = {
                    'total_matches': len(team_matches),
                    'wins': team_wins,
                    'win_rate': win_rate,
                    'venue_performance': venue_performance,
                    'toss_win_rate': toss_win_rate,
                    'recent_form': recent_form
                }
            
            return team_stats
            
        except Exception as e:
            print(f"Error calculating team statistics: {e}")
            return {}
    
    def get_player_statistics(self, deliveries):
        """Calculate player performance statistics"""
        try:
            player_stats = {}
            
            # Batsman stats
            batsman_stats = deliveries.groupby('batsman').agg({
                'batsman_runs': ['sum', 'count'],
                'match_id': 'nunique'
            }).round(2)
            batsman_stats.columns = ['total_runs', 'balls_faced', 'matches']
            batsman_stats['batting_average'] = (batsman_stats['total_runs'] / batsman_stats['matches']).round(2)
            batsman_stats['strike_rate'] = (batsman_stats['total_runs'] / batsman_stats['balls_faced'] * 100).round(2)
            
            # Bowler stats
            bowler_stats = deliveries.groupby('bowler').agg({
                'match_id': 'nunique',
                'wide_runs': 'sum',
                'noball_runs': 'sum'
            }).round(2)
            bowler_stats.columns = ['matches', 'wides', 'no_balls']
            
            # Wickets taken
            wickets = deliveries[deliveries['player_dismissed'].notna()].groupby('bowler').size()
            bowler_stats['wickets'] = wickets.fillna(0)
            
            # Economy rate
            bowler_overs = deliveries.groupby('bowler')['over'].nunique()
            bowler_stats['overs'] = bowler_overs
            bowler_stats['economy_rate'] = (deliveries.groupby('bowler')['total_runs'].sum() / bowler_stats['overs']).round(2)
            
            player_stats = {
                'batsmen': batsman_stats,
                'bowlers': bowler_stats
            }
            
            return player_stats
            
        except Exception as e:
            print(f"Error calculating player statistics: {e}")
            return {}
    
    def get_venue_statistics(self, matches):
        """Calculate venue-specific statistics"""
        try:
            venue_stats = {}
            
            for venue in matches['venue'].unique():
                venue_matches = matches[matches['venue'] == venue]
                
                # Toss decision impact
                bat_first = venue_matches[venue_matches['toss_decision'] == 'bat']
                bat_first_wins = len(bat_first[bat_first['toss_winner'] == bat_first['winner']])
                bat_first_rate = (bat_first_wins / len(bat_first) * 100) if len(bat_first) > 0 else 0
                
                # Team performance at venue
                team_performance = {}
                for team in set(matches['team1'].unique()) | set(matches['team2'].unique()):
                    team_venue_matches = venue_matches[(venue_matches['team1'] == team) | (venue_matches['team2'] == team)]
                    if len(team_venue_matches) > 0:
                        team_venue_wins = len(team_venue_matches[team_venue_matches['winner'] == team])
                        team_rate = (team_venue_wins / len(team_venue_matches) * 100)
                        team_performance[team] = team_rate
                
                venue_stats[venue] = {
                    'total_matches': len(venue_matches),
                    'bat_first_win_rate': bat_first_rate,
                    'team_performance': team_performance
                }
            
            return venue_stats
            
        except Exception as e:
            print(f"Error calculating venue statistics: {e}")
            return {}
    
    def fetch_live_data(self, url=None):
        """Fetch live data from external sources (placeholder for future implementation)"""
        try:
            # This is a placeholder for future real-time data integration
            # Would integrate with ESPN Cricinfo or similar APIs
            
            print("Live data fetching not yet implemented")
            return None
            
        except Exception as e:
            print(f"Error fetching live data: {e}")
            return None
    
    def export_data(self, data, filename, format='csv'):
        """Export data to various formats"""
        try:
            if format.lower() == 'csv':
                data.to_csv(filename, index=False)
            elif format.lower() == 'excel':
                data.to_excel(filename, index=False)
            else:
                print(f"Unsupported format: {format}")
                return False
            
            print(f"Data exported to {filename}")
            return True
            
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
    
    def get_data_summary(self, matches, deliveries):
        """Generate comprehensive data summary"""
        try:
            summary = {
                'total_matches': len(matches),
                'total_deliveries': len(deliveries),
                'seasons': sorted(matches['season'].unique().tolist()),
                'teams': sorted(list(set(matches['team1'].unique()) | set(matches['team2'].unique()))),
                'venues': sorted(matches['venue'].unique().tolist()),
                'date_range': {
                    'start': matches['date'].min().strftime('%Y-%m-%d'),
                    'end': matches['date'].max().strftime('%Y-%m-%d')
                }
            }
            
            return summary
            
        except Exception as e:
            print(f"Error generating data summary: {e}")
            return {}

# Utility functions
def calculate_win_probability(team1_stats, team2_stats, venue, toss_winner, toss_decision):
    """Calculate win probability based on various factors"""
    try:
        # Base probability from overall win rates
        base_prob1 = team1_stats.get('win_rate', 50) / 100
        base_prob2 = team2_stats.get('win_rate', 50) / 100
        
        # Venue advantage
        venue_adv1 = team1_stats.get('venue_performance', {}).get(venue, 50) / 100
        venue_adv2 = team2_stats.get('venue_performance', {}).get(venue, 50) / 100
        
        # Recent form
        form1 = team1_stats.get('recent_form', 50) / 100
        form2 = team2_stats.get('recent_form', 50) / 100
        
        # Toss advantage
        toss_adv1 = 1.0 if toss_winner == team1_stats.get('name', '') else 0.5
        toss_adv2 = 1.0 if toss_winner == team2_stats.get('name', '') else 0.5
        
        # Calculate final probabilities
        prob1 = (base_prob1 * 0.3 + venue_adv1 * 0.25 + form1 * 0.25 + toss_adv1 * 0.2)
        prob2 = (base_prob2 * 0.3 + venue_adv2 * 0.25 + form2 * 0.25 + toss_adv2 * 0.2)
        
        # Normalize
        total_prob = prob1 + prob2
        prob1 = prob1 / total_prob
        prob2 = prob2 / total_prob
        
        return prob1, prob2
        
    except Exception as e:
        print(f"Error calculating win probability: {e}")
        return 0.5, 0.5

def generate_match_report(match_data, team_stats, venue_stats):
    """Generate detailed match report"""
    try:
        report = {
            'match_info': match_data,
            'team_analysis': {},
            'venue_analysis': venue_stats.get(match_data['venue'], {}),
            'prediction_factors': {}
        }
        
        # Team analysis
        for team in [match_data['team1'], match_data['team2']]:
            if team in team_stats:
                report['team_analysis'][team] = team_stats[team]
        
        # Prediction factors
        report['prediction_factors'] = {
            'venue_advantage': 'Neutral',  # Would calculate based on venue stats
            'toss_impact': 'Medium',       # Would calculate based on historical data
            'form_factor': 'Recent form considered',
            'head_to_head': 'Historical H2H analyzed'
        }
        
        return report
        
    except Exception as e:
        print(f"Error generating match report: {e}")
        return {}

if __name__ == "__main__":
    # Test the data manager
    dm = DataManager()
    matches, deliveries = dm.load_data()
    
    if matches is not None:
        matches_clean, deliveries_clean = dm.clean_data(matches, deliveries)
        team_stats = dm.get_team_statistics(matches_clean, deliveries_clean)
        player_stats = dm.get_player_statistics(deliveries_clean)
        venue_stats = dm.get_venue_statistics(matches_clean)
        
        print(f"Team stats calculated for {len(team_stats)} teams")
        print(f"Player stats calculated for {len(player_stats.get('batsmen', []))} batsmen and {len(player_stats.get('bowlers', []))} bowlers")
        print(f"Venue stats calculated for {len(venue_stats)} venues")
