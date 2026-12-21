
import { useState } from 'react'

import {
  LayoutDashboard,
  BarChart3,
  Music2,
  Mic2,
  Clock3,
  UserRound,
  Search,
  Bell,
  Play,
  Headphones,
  TrendingUp,
  Heart,
  Disc3,
  Users,
  UserPlus,
  Check,
  Sparkles
} from 'lucide-react'

import {
  AreaChart, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts'

import './App.css'

const weeklyData = [
  { day: 'Mon', minutes: 45 },
  { day: 'Tue', minutes: 60 },
  { day: 'Wed', minutes: 30 },
  { day: 'Thu', minutes: 90 },
  { day: 'Fri', minutes: 75 },
  { day: 'Sat', minutes: 120 },
  { day: 'Sun', minutes: 80 },
]
const discoveryUsers = [
  {
    id: 1,
    name: 'Rahul Sharma',
    username: '@rahulmusic',
    initials: 'RS',
    color: '#7149c6',
    compatibility: 96,
    artists: ['The Weeknd', 'Arijit Singh', 'Ed Sheeran'],
    genres: ['Pop', 'Bollywood', 'R&B'],
    song: 'Blinding Lights'
  },
  {
    id: 2,
    name: 'Priya Verma',
    username: '@priyavibes',
    initials: 'PV',
    color: '#c04d91',
    compatibility: 91,
    artists: ['Arijit Singh', 'Shreya Ghoshal'],
    genres: ['Bollywood', 'Pop'],
    song: 'Kesariya'
  },
  {
    id: 3,
    name: 'Aditya Singh',
    username: '@adityabeats',
    initials: 'AS',
    color: '#278b79',
    compatibility: 87,
    artists: ['Ed Sheeran', 'The Weeknd'],
    genres: ['Pop', 'Rock'],
    song: 'Perfect'
  },
  {
    id: 4,
    name: 'Sneha Patel',
    username: '@snehatunes',
    initials: 'SP',
    color: '#bb773c',
    compatibility: 82,
    artists: ['Arijit Singh', 'Ed Sheeran'],
    genres: ['Bollywood', 'Acoustic'],
    song: 'Perfect'
  }
];


const tracks = [
  {
    name: 'Blinding Lights',
    artist: 'The Weeknd',
    time: '3:20',
    color: '#8e44ad',
    image: 'https://coverartarchive.org/release/9168c3ba-4a56-4232-84d5-9e8ef1b77091/front-250'
  },
  {
    name: 'Starboy',
    artist: 'The Weeknd',
    time: '3:50',
    color: '#d35400',
    image: 'https://coverartarchive.org/release/67558ab8-557b-4942-8e65-18dc256224c6/front-250'
  },
  {
    name: 'Perfect',
    artist: 'Ed Sheeran',
    time: '4:23',
    color: '#2471a3',
    image: 'https://coverartarchive.org/release/6764f2cb-1558-4bfb-82da-4ad883efc5b5/front-250'
  },
  {
    name: 'Kesariya',
    artist: 'Arijit Singh',
    time: '4:28',
    color: '#b9770e',
    image: 'https://coverartarchive.org/release/830dd6a3-a712-42ba-bd23-c0444dba8c96/front-250'
  }
]
const artists = [
  {
    name: 'The Weeknd',
    genre: 'Pop',
    color: '#8e44ad',
    image: 'https://commons.wikimedia.org/wiki/Special:FilePath/The_Weeknd.jpg?width=300'
  },
  {
    name: 'Arijit Singh',
    genre: 'Bollywood',
    color: '#d35400',
    image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Arijit_Singh_%28cropped%29.jpg?width=300'
  },
  {
    name: 'Ed Sheeran',
    genre: 'Pop',
    color: '#2471a3',
    image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Ed_Sheeran.jpg?width=300'
  }
]

const recentTracks = [
  { name: 'Blinding Lights', artist: 'The Weeknd', time: 'Recently played', duration: '3:20' },
  { name: 'Kesariya', artist: 'Arijit Singh', time: 'Earlier today', duration: '4:28' },
  { name: 'Perfect', artist: 'Ed Sheeran', time: 'Yesterday', duration: '4:23' }
]

const navigation = [
  { name: 'Discover People', icon: Users },
  { name: 'Dashboard', icon: LayoutDashboard },
  { name: 'Statistics', icon: BarChart3 },
  { name: 'Top Tracks', icon: Music2 },
  { name: 'Top Artists', icon: Mic2 },
  { name: 'Recently Played', icon: Clock3 },
  { name: 'Profile', icon: UserRound }
]

function App() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [peopleSearch, setPeopleSearch] = useState('')
  const [sentRequests, setSentRequests] = useState([])
  const [search, setSearch] = useState('')
  const [artistSearch, setArtistSearch] = useState('')
  const filteredTracks = tracks.filter(track =>
    `${track.name} ${track.artist}`.toLowerCase().includes(search.toLowerCase())
  )

  const filteredArtists = artists.filter(artist =>
    `${artist.name} ${artist.genre}`
      .toLowerCase()
      .includes(artistSearch.toLowerCase())
  )

  const visiblePeople = discoveryUsers
    .filter(person =>
      `${person.name} ${person.username} ${person.artists.join(' ')} ${person.genres.join(' ')}`
        .toLowerCase()
        .includes(peopleSearch.toLowerCase())
    )
    .sort((a, b) => b.compatibility - a.compatibility)


  const showChart = () => (
    <div className="panel chart-panel">
      <div className="panel-heading">
        <div>
          <h3>Weekly Listening Activity</h3>
          <p>Your music activity this week</p>
        </div>
        <span className="chart-label">THIS WEEK</span>
      </div>
      <div className="chart">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={weeklyData}>
            <defs>
              <linearGradient id="musicGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#1ed760" stopOpacity={0.4} />
                <stop offset="100%" stopColor="#1ed760" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#30343b" strokeDasharray="3 3" />
            <XAxis dataKey="day" stroke="#888" />
            <YAxis stroke="#888" />
            <Tooltip contentStyle={{ background: '#20242b', border: '1px solid #333' }} />
            <Area type="monotone" dataKey="hours" stroke="#1ed760"
              fill="url(#musicGradient)" strokeWidth={3} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  )

  const showTracks = (items) => (
    <div className="panel tracks-panel">
      {items.length === 0 ? (
        <p>No matching songs found.</p>
      ) : items.map((track, index) => (
        <div className="track-row" key={track.name}>
          <span className="track-number">{index + 1}</span>
          <div
            className="track-cover"
            style={{ background: track.color || '#2471a3' }}
          >
            {track.image ? (
              <img
                src={track.image}
                alt={`${track.name} album cover`}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  borderRadius: '10px'
                }}
              />
            ) : (
              <Music2 />
            )}
          </div>
          <div className="track-info">
            <strong>{track.name}</strong>
            <span>{track.artist}</span>
          </div>
          <span className="track-time">{track.time || track.duration}</span>
          <Play size={16} className="play-icon" />
        </div>
      ))}
    </div>
  )

  const showArtists = () => (
    <div className="panel">
      <input
        type="text"
        placeholder="Search artists..."
        value={artistSearch}
        onChange={(e) => setArtistSearch(e.target.value)}
        style={{
          width: '100%',
          padding: '12px',
          marginBottom: '20px',
          borderRadius: '8px',
          border: '1px solid #444',
          background: '#222',
          color: 'white',
          fontSize: '14px'
        }}
      />
      {filteredArtists.map((artist, index) => (
        <div className="artist-row" key={artist.name}>
          <div
            className="artist-avatar"
            style={{
              background: artist.color,
              overflow: 'hidden'
            }}
          >
            {artist.image ? (
              <img
                src={artist.image}
                alt={artist.name}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  borderRadius: '10px'
                }}
              />
            ) : (
              artist.name[0]
            )}
          </div>
          <div className="artist-info">
            <strong>{artist.name}</strong>
            <span>{artist.genre}</span>
          </div>
          <span className="rank">#{index + 1}</span>
        </div>
      ))}
    </div>
  )

  return (
    <div className="app">
      <aside className="sidebar">
        <h2 className="brand"><Disc3 /> SoundTrack</h2>
        <p className="menu-label">MENU</p>

        {navigation.map(item => {
          const Icon = item.icon
          return (
            <button
              key={item.name}
              className={`nav-item ${activePage === item.name ? 'active' : ''}`}
              onClick={() => {
                setActivePage(item.name)
                setSearch('')
              }}
            >
              <Icon size={19} />
              {item.name}
            </button>
          )
        })}

        <div className="sidebar-bottom">
          <Headphones size={30} />
          <p>Your music, your story.</p>
          <span>Track every beat.</span>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="welcome">YOUR PERSONAL MUSIC SPACE</p>
            <h1>{activePage}</h1>
          </div>
          <div className="top-actions">
            <button className="icon-button" aria-label="Search"
              onClick={() => setActivePage('Top Tracks')}>
              <Search />
            </button>
            <button className="icon-button" aria-label="Notifications"
              onClick={() => alert('No new notifications')}>
              <Bell />
            </button>
            <div className="avatar">A</div>
          </div>
        </header>

        {activePage === 'Dashboard' && (
          <>
            <section className="hero-card">
              <div>
                <span className="hero-tag">YOUR PERSONAL MUSIC SPACE</span>
                <h2>Feel the music.<br />Track your journey.</h2>
                <p>Explore your listening habits and discover your music story.</p>
                <button className="spotify-button"
                  onClick={() => alert('Spotify authentication will be added after backend integration.')}>
                  <Play size={17} fill="currentColor" />
                  Connect Spotify
                </button>
              </div>
              <div className="hero-icon"><Headphones size={110} /></div>
            </section>

            <section className="stats-grid">
              <div className="stat-card">
                <Clock3 />
                <p>Total Listening Time</p>
                <h2>124 <span>hrs</span></h2>
                <small>Demo statistic</small>
              </div>
              <div className="stat-card">
                <Music2 />
                <p>Tracks Played</p>
                <h2>1,280</h2>
                <small>Demo statistic</small>
              </div>
              <div className="stat-card">
                <Mic2 />
                <p>Top Artist</p>
                <h2>The Weeknd</h2>
                <small>Most played artist</small>
              </div>
              <div className="stat-card">
                <Heart />
                <p>Favourite Genre</p>
                <h2>Pop</h2>
                <small>Your favourite style</small>
              </div>
            </section>

            <section className="content-grid">
              {showChart()}
              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Top Artists</h3>
                    <p>Your favourite artists</p>
                  </div>
                </div>
                {showArtists()}
              </div>
            </section>

            <section className="panel">
              <div className="panel-heading">
                <h3>Top Tracks</h3>
              </div>
              {showTracks(tracks)}
            </section>
          </>
        )}

        {activePage === 'Statistics' && (
          <>
            <section className="stats-grid">
              <div className="stat-card">
                <Clock3 /><p>Total Listening Time</p>
                <h2>124 hrs</h2><small>Demo statistic</small>
              </div>
              <div className="stat-card">
                <Music2 /><p>Tracks Played</p>
                <h2>1,280</h2><small>Demo statistic</small>
              </div>
              <div className="stat-card">
                <Mic2 /><p>Top Artist</p>
                <h2>The Weeknd</h2><small>Demo statistic</small>
              </div>
              <div className="stat-card">
                <Heart /><p>Favourite Genre</p>
                <h2>Pop</h2><small>Demo statistic</small>
              </div>
            </section>
            {showChart()}
          </>
        )}

        {activePage === 'Top Tracks' && (
          <>
            <div className="panel-heading">
              <h3>Your Most Played Tracks</h3>
            </div>
            <input
              className="track-search"
              placeholder="Search songs or artists..."
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
            {showTracks(filteredTracks)}
          </>
        )}

        {activePage === 'Top Artists' && (
          <>
            <div className="panel-heading">
              <h3>Your Favourite Artists</h3>
            </div>
            {showArtists()}
          </>
        )}

        {activePage === 'Recently Played' && (
          <>
            <div className="panel-heading">
              <h3>Your Listening History</h3>
            </div>
            <div className="panel">
              {recentTracks.map((track, index) => (
                <div className="track-row" key={track.name}>
                  <span className="track-number">{index + 1}</span>
                  <div className="track-cover" style={{ background: '#2471a3' }}>
                    {tracks.find(song => song.name === track.name)?.image ? (
                      <img
                        src={tracks.find(song => song.name === track.name).image}
                        alt={`${track.name} album cover`}
                        style={{
                          width: '100%',
                          height: '100%',
                          objectFit: 'cover',
                          borderRadius: '10px'
                        }}
                      />
                    ) : (
                      <Music2 />
                    )}
                  </div>
                  <div className="track-info">
                    <strong>{track.name}</strong>
                    <span>{track.artist} · {track.time}</span>
                  </div>
                  <span className="track-time">{track.duration}</span>
                </div>
              ))}
            </div>
          </>
        )}

        {activePage === 'Discover People' && (
          <div className="panel">
            <h2>Discover People 🎧</h2>
            <p>Find people who share your music taste.</p>

            <input
              type="text"
              placeholder="Search people, artists or genres..."
              value={peopleSearch}
              onChange={(e) => setPeopleSearch(e.target.value)}
            />

            <div className="artist-grid">
              {visiblePeople.map((person) => (
                <div className="panel" key={person.username}>
                  <h3>{person.name}</h3>
                  <p>@{person.username}</p>

                  <h2>{person.compatibility}% Match</h2>

                  <p>Common Artists:</p>
                  <p>{person.artists.join(', ')}</p>

                  <p>Genres:</p>
                  <p>{person.genres.join(', ')}</p>

                  <button
                    onClick={() =>
                      setSentRequests([...sentRequests, person.username])
                    }
                  >
                    {sentRequests.includes(person.username)
                      ? 'Request Sent'
                      : 'Connect'}
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {activePage === 'Profile' && (
          <div className="panel profile-panel">
            <div className="profile-avatar">A</div>
            <h2>SoundTrack User</h2>
            <p>Your personal music listening profile</p>
            <div className="profile-detail">
              <strong>Account:</strong> Demo User
            </div>
            <div className="profile-detail">
              <strong>Favourite Artist:</strong> The Weeknd
            </div>
            <div className="profile-detail">
              <strong>Favourite Genre:</strong> Pop
            </div>
            <p className="profile-note">Connect Spotify to display your real account information.</p>
          </div>
        )}

        <footer>
          SoundTrack © 2026 | Your Personal Spotify Listening Tracker
        </footer>
      </main>
    </div>
  )
}

export default App
