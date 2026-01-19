import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useSoundEngine = defineStore('soundEngine', () => {
    // State
    const sfxEnabled = ref(true)
    const bgmEnabled = ref(false)
    const currentBgm = ref(null)

    // Ghost Pack / Nexus Amp State
    const playlist = ref([])
    const currentTrackIndex = ref(-1)
    const isPlaying = ref(false)
    const currentAudio = ref(null)

    // Actions
    const playSFX = (soundFile) => {
        if (!sfxEnabled.value) return
        const audio = new Audio(`/media/audio/sfx/${soundFile}`)
        audio.volume = 0.5
        audio.play().catch(e => console.warn("SFX Playback blocked", e))
    }

    const loadPlaylist = async () => {
        try {
            // Fetch from API
            // For now, mockup if API not ready, but we implemented the router.
            // Assumption: Proxy configured or direct URL
            const res = await fetch('/api/tracks/')
            if (res.ok) {
                playlist.value = await res.json()
            } else {
                console.error("Failed to load playlist")
            }
        } catch (e) {
            console.error("Playlist fetch error", e)
        }
    }

    const playTrack = (index) => {
        if (currentAudio.value) {
            currentAudio.value.pause()
        }

        if (index < 0 || index >= playlist.value.length) return

        const track = playlist.value[index]
        currentTrackIndex.value = index

        // Construct path
        const audio = new Audio(`/media/audio/${track.file_path}`) // Assuming files are flat in /media/audio or matched to seeding
        // Ideally seeding path matches actual storage.

        audio.volume = 0.4
        audio.addEventListener('ended', nextTrack)

        audio.play().then(() => {
            isPlaying.value = true
        }).catch(e => {
            console.warn("Track playback blocked", e)
            isPlaying.value = false
        })

        currentAudio.value = audio
    }

    const pauseTrack = () => {
        if (currentAudio.value) {
            currentAudio.value.pause()
            isPlaying.value = false
        }
    }

    const resumeTrack = () => {
        if (currentAudio.value && !isPlaying.value) {
            currentAudio.value.play()
            isPlaying.value = true
        } else if (!currentAudio.value && playlist.value.length > 0) {
            playTrack(0)
        }
    }

    const nextTrack = () => {
        let nextIndex = currentTrackIndex.value + 1
        if (nextIndex >= playlist.value.length) nextIndex = 0 // Loop
        playTrack(nextIndex)
    }

    const prevTrack = () => {
        let prevIndex = currentTrackIndex.value - 1
        if (prevIndex < 0) prevIndex = playlist.value.length - 1 // Loop
        playTrack(prevIndex)
    }

    const currentTrack = computed(() => {
        if (currentTrackIndex.value >= 0 && currentTrackIndex.value < playlist.value.length) {
            return playlist.value[currentTrackIndex.value]
        }
        return null
    })

    return {
        sfxEnabled,
        playlist,
        currentTrack,
        isPlaying,
        playSFX,
        loadPlaylist,
        playTrack,
        pauseTrack,
        resumeTrack,
        nextTrack,
        prevTrack
    }
})
