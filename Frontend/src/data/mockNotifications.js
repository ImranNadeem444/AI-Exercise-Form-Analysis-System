
const now = Date.now();

export const INITIAL_NOTIFICATIONS = [
  {
    id: "seed-1",
    type: "upload",
    title: "Video analyzed",
    message: "Your plank_hold.mp4 upload finished analysis — 91% form score.",
    read: false,
    timestamp: now - 1000 * 60 * 40, // 40 min ago
  },
  {
    id: "seed-2",
    type: "session",
    title: "Session complete",
    message: "Squats session logged — 88% form score.",
    read: false,
    timestamp: now - 1000 * 60 * 60 * 5, // 5 hr ago
  },
  {
    id: "seed-3",
    type: "system",
    title: "Welcome to FormTrack",
    message: "Start an exercise or upload a video to get your first AI form report.",
    read: true,
    timestamp: now - 1000 * 60 * 60 * 24 * 2, // 2 days ago
  },
];
