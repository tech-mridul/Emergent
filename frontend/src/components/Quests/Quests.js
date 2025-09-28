import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Progress } from '../ui/progress';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { 
  Search,
  Filter,
  Trophy,
  Target,
  Clock,
  Leaf,
  Droplets,
  Bug,
  Recycle,
  Play,
  CheckCircle,
  Star,
  ChevronRight
} from 'lucide-react';

const Quests = () => {
  const { user } = useAuth();
  const [quests, setQuests] = useState([]);
  const [myQuests, setMyQuests] = useState([]);
  const [personalizedQuests, setPersonalizedQuests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('available');
  const [searchTerm, setSearchTerm] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [difficultyFilter, setDifficultyFilter] = useState('');

  const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
  const API = `${BACKEND_URL}/api`;

  useEffect(() => {
    fetchQuests();
    fetchMyQuests();
    fetchPersonalizedQuests();
  }, []);

  const fetchQuests = async () => {
    try {
      const params = {};
      if (categoryFilter) params.category = categoryFilter;
      if (difficultyFilter) params.difficulty = difficultyFilter;

      const response = await axios.get(`${API}/quests`, { params });
      setQuests(response.data);
    } catch (error) {
      console.error('Error fetching quests:', error);
    }
  };

  const fetchMyQuests = async () => {
    try {
      const response = await axios.get(`${API}/my-quests`);
      setMyQuests(response.data);
    } catch (error) {
      console.error('Error fetching my quests:', error);
    }
  };

  const fetchPersonalizedQuests = async () => {
    try {
      const response = await axios.get(`${API}/quests/personalized`);
      setPersonalizedQuests(response.data);
    } catch (error) {
      console.error('Error fetching personalized quests:', error);
    } finally {
      setLoading(false);
    }
  };

  const startQuest = async (questId) => {
    try {
      await axios.post(`${API}/quests/${questId}/start`);
      fetchMyQuests(); // Refresh my quests
    } catch (error) {
      console.error('Error starting quest:', error);
    }
  };

  const getCategoryIcon = (category) => {
    const icons = {
      soil_health: Leaf,
      organic_farming: Recycle,
      water_management: Droplets,
      crop_rotation: Target,
      pest_control: Bug,
      sustainable_practices: Trophy
    };
    return icons[category] || Leaf;
  };

  const getDifficultyColor = (difficulty) => {
    const colors = {
      beginner: 'bg-green-100 text-green-800',
      intermediate: 'bg-yellow-100 text-yellow-800',
      advanced: 'bg-red-100 text-red-800'
    };
    return colors[difficulty] || 'bg-gray-100 text-gray-800';
  };

  const filteredQuests = quests.filter(quest =>
    quest.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    quest.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3, 4, 5, 6].map(i => (
              <div key={i} className="h-64 bg-gray-200 rounded-lg"></div>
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
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Sustainable Farming Quests</h1>
        <p className="text-gray-600">
          Complete challenges to learn sustainable farming practices and earn points
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Trophy className="h-8 w-8 text-yellow-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Completed</p>
                <p className="text-2xl font-bold">{myQuests.filter(q => q.progress.status === 'completed').length}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Target className="h-8 w-8 text-blue-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">In Progress</p>
                <p className="text-2xl font-bold">{myQuests.filter(q => q.progress.status === 'in_progress').length}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Star className="h-8 w-8 text-purple-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Available</p>
                <p className="text-2xl font-bold">{quests.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <Leaf className="h-8 w-8 text-green-500 mr-3" />
              <div>
                <p className="text-sm font-medium text-gray-600">Points Earned</p>
                <p className="text-2xl font-bold">{user?.total_points || 0}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'available', name: 'Available Quests', count: quests.length },
            { id: 'my-quests', name: 'My Quests', count: myQuests.length },
            { id: 'personalized', name: 'AI Personalized', count: personalizedQuests.length }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-1 border-b-2 font-medium text-sm whitespace-nowrap ${
                activeTab === tab.id
                  ? 'border-green-500 text-green-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.name}
              {tab.count > 0 && (
                <span className={`ml-2 py-0.5 px-2 rounded-full text-xs ${
                  activeTab === tab.id ? 'bg-green-100 text-green-600' : 'bg-gray-100 text-gray-600'
                }`}>
                  {tab.count}
                </span>
              )}
            </button>
          ))}
        </nav>
      </div>

      {/* Filters - only show for available quests */}
      {activeTab === 'available' && (
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
            <Input
              type="text"
              placeholder="Search quests..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>
          
          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger className="w-full sm:w-48">
              <SelectValue placeholder="Category" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">All Categories</SelectItem>
              <SelectItem value="soil_health">Soil Health</SelectItem>
              <SelectItem value="organic_farming">Organic Farming</SelectItem>
              <SelectItem value="water_management">Water Management</SelectItem>
              <SelectItem value="crop_rotation">Crop Rotation</SelectItem>
              <SelectItem value="pest_control">Pest Control</SelectItem>
              <SelectItem value="sustainable_practices">Sustainable Practices</SelectItem>
            </SelectContent>
          </Select>

          <Select value={difficultyFilter} onValueChange={setDifficultyFilter}>
            <SelectTrigger className="w-full sm:w-48">
              <SelectValue placeholder="Difficulty" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">All Levels</SelectItem>
              <SelectItem value="beginner">Beginner</SelectItem>
              <SelectItem value="intermediate">Intermediate</SelectItem>
              <SelectItem value="advanced">Advanced</SelectItem>
            </SelectContent>
          </Select>
        </div>
      )}

      {/* Quest Content */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Available Quests Tab */}
        {activeTab === 'available' && filteredQuests.map((quest) => {
          const CategoryIcon = getCategoryIcon(quest.category);
          const isStarted = myQuests.some(mq => mq.quest.id === quest.id);
          
          return (
            <Card key={quest.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-2">
                    <CategoryIcon className="h-5 w-5 text-green-600" />
                    <Badge className={getDifficultyColor(quest.difficulty)}>
                      {quest.difficulty}
                    </Badge>
                  </div>
                  <Badge variant="outline" className="text-yellow-600">
                    +{quest.points_reward} pts
                  </Badge>
                </div>
                <CardTitle className="text-lg">{quest.title}</CardTitle>
                <CardDescription>{quest.description}</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center text-sm text-gray-600">
                    <Clock className="h-4 w-4 mr-2" />
                    {quest.duration_days} days
                  </div>
                  
                  {quest.applicable_crops?.length > 0 && (
                    <div>
                      <p className="text-sm font-medium mb-2">Applicable Crops:</p>
                      <div className="flex flex-wrap gap-1">
                        {quest.applicable_crops.slice(0, 3).map(crop => (
                          <Badge key={crop} variant="secondary" className="text-xs">
                            {crop}
                          </Badge>
                        ))}
                        {quest.applicable_crops.length > 3 && (
                          <Badge variant="secondary" className="text-xs">
                            +{quest.applicable_crops.length - 3} more
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}

                  <Button 
                    onClick={() => startQuest(quest.id)}
                    disabled={isStarted}
                    className="w-full"
                  >
                    {isStarted ? (
                      <>
                        <CheckCircle className="h-4 w-4 mr-2" />
                        Already Started
                      </>
                    ) : (
                      <>
                        <Play className="h-4 w-4 mr-2" />
                        Start Quest
                      </>
                    )}
                  </Button>
                </div>
              </CardContent>
            </Card>
          );
        })}

        {/* My Quests Tab */}
        {activeTab === 'my-quests' && myQuests.map((questProgress) => {
          const CategoryIcon = getCategoryIcon(questProgress.quest.category);
          
          return (
            <Card key={questProgress.progress.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-2">
                    <CategoryIcon className="h-5 w-5 text-green-600" />
                    <Badge 
                      variant={questProgress.progress.status === 'completed' ? 'default' : 'secondary'}
                    >
                      {questProgress.progress.status.replace('_', ' ')}
                    </Badge>
                  </div>
                  <Badge variant="outline" className="text-yellow-600">
                    +{questProgress.quest.points_reward} pts
                  </Badge>
                </div>
                <CardTitle className="text-lg">{questProgress.quest.title}</CardTitle>
                <CardDescription>{questProgress.quest.description}</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-2">
                      <span>Progress</span>
                      <span>{questProgress.progress.progress_percentage}%</span>
                    </div>
                    <Progress value={questProgress.progress.progress_percentage} className="h-2" />
                  </div>
                  
                  <Button 
                    variant={questProgress.progress.status === 'completed' ? 'secondary' : 'default'}
                    className="w-full"
                  >
                    {questProgress.progress.status === 'completed' ? 'Completed' : 'Continue'}
                    <ChevronRight className="h-4 w-4 ml-2" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          );
        })}

        {/* AI Personalized Tab */}
        {activeTab === 'personalized' && personalizedQuests.map((quest, index) => {
          const CategoryIcon = getCategoryIcon(quest.category);
          
          return (
            <Card key={index} className="hover:shadow-lg transition-shadow border-purple-200">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-2">
                    <CategoryIcon className="h-5 w-5 text-purple-600" />
                    <Badge className="bg-purple-100 text-purple-800">
                      AI Generated
                    </Badge>
                    <Badge className={getDifficultyColor(quest.difficulty)}>
                      {quest.difficulty}
                    </Badge>
                  </div>
                  <Badge variant="outline" className="text-yellow-600">
                    +{quest.points_reward} pts
                  </Badge>
                </div>
                <CardTitle className="text-lg">{quest.title}</CardTitle>
                <CardDescription>{quest.description}</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center text-sm text-gray-600">
                    <Clock className="h-4 w-4 mr-2" />
                    {quest.duration_days} days
                  </div>
                  
                  {quest.applicable_crops?.length > 0 && (
                    <div>
                      <p className="text-sm font-medium mb-2">Applicable Crops:</p>
                      <div className="flex flex-wrap gap-1">
                        {quest.applicable_crops.slice(0, 3).map(crop => (
                          <Badge key={crop} variant="secondary" className="text-xs">
                            {crop}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  <Button className="w-full bg-purple-600 hover:bg-purple-700">
                    <Star className="h-4 w-4 mr-2" />
                    Start AI Quest
                  </Button>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Empty States */}
      {activeTab === 'available' && filteredQuests.length === 0 && (
        <div className="text-center py-12">
          <Search className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No quests found</h3>
          <p className="text-gray-600">Try adjusting your search or filter criteria.</p>
        </div>
      )}

      {activeTab === 'my-quests' && myQuests.length === 0 && (
        <div className="text-center py-12">
          <Target className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No active quests</h3>
          <p className="text-gray-600">Start your first quest to begin your sustainable farming journey!</p>
          <Button className="mt-4" onClick={() => setActiveTab('available')}>
            Browse Available Quests
          </Button>
        </div>
      )}
    </div>
  );
};

export default Quests;