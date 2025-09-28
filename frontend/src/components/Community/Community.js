import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar';
import { 
  Trophy, 
  Medal, 
  Crown, 
  MapPin, 
  TrendingUp,
  Users,
  Award,
  Zap,
  Leaf,
  Target
} from 'lucide-react';

const Community = () => {
  const { user } = useAuth();
  const [leaderboard, setLeaderboard] = useState([]);
  const [loading, setLoading] = useState(true);
  const [locationFilter, setLocationFilter] = useState('');

  const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
  const API = `${BACKEND_URL}/api`;

  useEffect(() => {
    fetchLeaderboard();
  }, [locationFilter]);

  const fetchLeaderboard = async () => {
    try {
      const params = {};
      if (locationFilter) params.location_filter = locationFilter;
      
      const response = await axios.get(`${API}/leaderboard`, { params });
      setLeaderboard(response.data);
    } catch (error) {
      console.error('Error fetching leaderboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRankIcon = (rank) => {
    switch(rank) {
      case 1: return <Crown className="h-6 w-6 text-yellow-500" />;
      case 2: return <Medal className="h-6 w-6 text-gray-400" />;
      case 3: return <Medal className="h-6 w-6 text-amber-600" />;
      default: return <span className="text-lg font-bold text-gray-600">#{rank}</span>;
    }
  };

  const getRankBadgeColor = (rank) => {
    switch(rank) {
      case 1: return "bg-gradient-to-r from-yellow-400 to-yellow-600 text-white";
      case 2: return "bg-gradient-to-r from-gray-300 to-gray-500 text-white";
      case 3: return "bg-gradient-to-r from-amber-400 to-amber-600 text-white";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  const keralaDistricts = [
    'Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha', 'Kottayam',
    'Idukki', 'Ernakulam', 'Thrissur', 'Palakkad', 'Malappuram', 'Kozhikode',
    'Wayanad', 'Kannur', 'Kasaragod'
  ];

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
          <div className="space-y-4">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="h-20 bg-gray-200 rounded-lg"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Kerala Farmers Community</h1>
        <p className="text-gray-600">
          Connect with fellow sustainable farmers and see how you rank in the community
        </p>
      </div>

      {/* Community Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Users className="h-8 w-8 text-blue-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Total Farmers</p>
                <p className="text-2xl font-bold">{leaderboard.total_users || 0}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <MapPin className="h-8 w-8 text-green-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Your Rank</p>
                <p className="text-2xl font-bold">#{leaderboard.user_rank || 'N/A'}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Trophy className="h-8 w-8 text-yellow-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Your Points</p>
                <p className="text-2xl font-bold">{user?.total_points || 0}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Leaf className="h-8 w-8 text-emerald-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Sustainability</p>
                <p className="text-2xl font-bold">{user?.sustainability_score || 0}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Location Filter */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <MapPin className="h-5 w-5" />
            Filter by District
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            <Button
              variant={locationFilter === '' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setLocationFilter('')}
            >
              All Kerala
            </Button>
            {keralaDistricts.map(district => (
              <Button
                key={district}
                variant={locationFilter === district ? 'default' : 'outline'}
                size="sm"
                onClick={() => setLocationFilter(district)}
              >
                {district}
              </Button>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Top 3 Farmers */}
      {leaderboard.leaderboard?.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Crown className="h-6 w-6 text-yellow-500" />
              Top Sustainable Farmers
              {locationFilter && <Badge variant="secondary">in {locationFilter}</Badge>}
            </CardTitle>
            <CardDescription>
              Leading farmers making the biggest environmental impact
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {leaderboard.leaderboard.slice(0, 3).map((farmer) => (
                <div
                  key={farmer.user_id}
                  className={`relative p-6 rounded-lg border-2 ${
                    farmer.rank === 1 ? 'border-yellow-300 bg-yellow-50' :
                    farmer.rank === 2 ? 'border-gray-300 bg-gray-50' :
                    'border-amber-300 bg-amber-50'
                  }`}
                >
                  {/* Rank Badge */}
                  <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                    <div className={`px-3 py-1 rounded-full text-sm font-bold ${getRankBadgeColor(farmer.rank)}`}>
                      #{farmer.rank}
                    </div>
                  </div>

                  <div className="text-center pt-4">
                    <Avatar className="w-16 h-16 mx-auto mb-3">
                      <AvatarImage src={`/avatars/farmer-${farmer.rank}.jpg`} />
                      <AvatarFallback className="text-lg">
                        {farmer.full_name.split(' ').map(n => n[0]).join('')}
                      </AvatarFallback>
                    </Avatar>
                    
                    <h3 className="font-bold text-lg">{farmer.full_name}</h3>
                    <p className="text-sm text-gray-600 mb-3">{farmer.farm_location}</p>
                    
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-600">Points</span>
                        <Badge className="bg-green-100 text-green-800">
                          {farmer.total_points}
                        </Badge>
                      </div>
                      
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-600">Sustainability</span>
                        <Badge variant="secondary">
                          {farmer.sustainability_score}
                        </Badge>
                      </div>
                      
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-600">Quests</span>
                        <Badge variant="outline">
                          {farmer.completed_quests}
                        </Badge>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Full Leaderboard */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Trophy className="h-5 w-5" />
            Community Leaderboard
            {locationFilter && <Badge variant="secondary">in {locationFilter}</Badge>}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {leaderboard.leaderboard?.map((farmer) => (
              <div
                key={farmer.user_id}
                className={`flex items-center justify-between p-4 rounded-lg border ${
                  farmer.user_id === user?.id ? 'border-green-300 bg-green-50' : 'border-gray-200'
                }`}
              >
                <div className="flex items-center space-x-4">
                  <div className="flex items-center justify-center w-10 h-10">
                    {getRankIcon(farmer.rank)}
                  </div>
                  
                  <Avatar className="w-10 h-10">
                    <AvatarImage src={`/avatars/farmer-${farmer.rank}.jpg`} />
                    <AvatarFallback>
                      {farmer.full_name.split(' ').map(n => n[0]).join('')}
                    </AvatarFallback>
                  </Avatar>
                  
                  <div>
                    <h4 className="font-medium">
                      {farmer.full_name}
                      {farmer.user_id === user?.id && (
                        <Badge className="ml-2 text-xs bg-green-100 text-green-800">You</Badge>
                      )}
                    </h4>
                    <p className="text-sm text-gray-600 flex items-center">
                      <MapPin className="h-3 w-3 mr-1" />
                      {farmer.farm_location}
                    </p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-4 text-sm">
                  <div className="text-center">
                    <p className="font-medium text-green-600">{farmer.total_points}</p>
                    <p className="text-gray-500">Points</p>
                  </div>
                  
                  <div className="text-center">
                    <p className="font-medium text-blue-600">{farmer.sustainability_score}</p>
                    <p className="text-gray-500">Eco Score</p>
                  </div>
                  
                  <div className="text-center">
                    <p className="font-medium text-purple-600">{farmer.completed_quests}</p>
                    <p className="text-gray-500">Quests</p>
                  </div>
                  
                  <div className="text-center">
                    <p className="font-medium text-orange-600">{farmer.badges_count}</p>
                    <p className="text-gray-500">Badges</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
          
          {(!leaderboard.leaderboard || leaderboard.leaderboard.length === 0) && (
            <div className="text-center py-12">
              <Users className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No farmers found</h3>
              <p className="text-gray-600">
                {locationFilter ? 
                  `No farmers found in ${locationFilter}. Try selecting a different district.` :
                  'Be the first to join the community!'
                }
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Call to Action */}
      <Card className="bg-gradient-to-r from-green-600 to-emerald-600 text-white">
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-xl font-bold mb-2">Ready to Climb the Leaderboard?</h3>
              <p className="text-green-100">
                Complete more sustainable farming quests to earn points and badges
              </p>
            </div>
            <Button variant="secondary" className="bg-white text-green-600 hover:bg-green-50">
              <Target className="h-4 w-4 mr-2" />
              Start New Quest
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Community;