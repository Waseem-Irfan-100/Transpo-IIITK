// Complete Transpo transit schedule data - updated with verified ground-truth timings across Pala, Valavoor, and Nechiphuzhoor.
// Each departure has: time (HH:MM 24h), operator name, bus type (ksrtc|private),
// destination (final terminus of that bus), and optional route notes.

// VAGAMON CONTACTS:
// KSRTC Erattupetta Depot: 0482-2272230
// KSRTC Kattappana Depot: 0486-8252333
// KSRTC Moolamattom Depot: 0486-2252045
// Vagamon Bus Timing Live WhatsApp: 9961309485, 9961933003
// Vagamon Police Station: 04869-248 250
// Vagamon Ambulance: 9961322332

// ==========================================
// TICKET PRICING & CONCESSIONS
// ==========================================
// • KSRTC LS (Ordinary) buses are FREE for females anywhere.
// • Pala <-> Nechiphuzhoor / Valavoor:
//     - Private / KSRTC LS (Ordinary) = ₹15
//     - KSRTC FP (Fast Passenger) = ₹18
//     - KSRTC SF/SP (Super Fast) = ₹19
// ==========================================

export const STOPS = [
  // ─────────────────────────────────────────────────────────────
  // ERNAKULAM DEPARTURES (To Pala via KSRTC Live Backend)
  // ─────────────────────────────────────────────────────────────
  {
    id: "ernakulam",
    name: "Ernakulam",
    short: "Ernakulam",
    departures: [
{ time: "04:53", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "04:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "05:03", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "05:15", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "05:25", operator: "St.Thomas", type: "private", destination: "Kottayam", note: "via Pala Kottaramattom · To Kottayam via Pala" },
      { time: "05:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "05:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "05:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Seethathodu", note: "via Pala KSRTC Depot · To Seethathodu via Pala" },
      { time: "06:10", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pathanamthitta", note: "via Pala KSRTC Depot · To Pathanamthitta via Pala" },
      { time: "06:45", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:55", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:57", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "07:15", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "07:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "07:40", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:53", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "08:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "08:07", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: "via Pala KSRTC Depot · To Kumily via Pala" },
      { time: "08:13", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:27", operator: "Allons", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "08:45", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:55", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "09:15", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:40", operator: "St thomas", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:42", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "09:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "10:10", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "10:32", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:40", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "11:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:20", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:52", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Mundakayam", note: "via Pala KSRTC Depot · To Mundakayam via Pala" },
      { time: "12:15", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:35", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:35", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "12:45", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:47", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "13:00", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:08", operator: "Allons", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "13:18", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thekkady", note: "via Pala KSRTC Depot · To Thekkady via Pala" },
      { time: "13:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "13:45", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:47", operator: "Thusharam", type: "private", destination: "Thekkady", note: "via Pala Kottaramattom · To Thekkady via Pala" },
      { time: "14:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thulapalli", note: "via Pala KSRTC Depot · To Thulapalli via Pala" },
      { time: "14:17", operator: "St. Thomas", type: "private", destination: "Kottayam", note: "via Pala Kottaramattom · To Kottayam via Pala" },
      { time: "14:20", operator: "KMS", type: "private", destination: "Thulapalli", note: "via Pala Kottaramattom · To Thulapalli via Pala" },
      { time: "14:22", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "14:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:45", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "15:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "15:07", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "15:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "15:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ranni", note: "via Pala KSRTC Depot · To Ranni via Pala" },
      { time: "15:42", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "15:53", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "15:55", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kattapana", note: "via Pala KSRTC Depot · To Kattapana via Pala" },
      { time: "16:00", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:17", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:35", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "16:55", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:57", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vagamon", note: "via Pala KSRTC Depot · To Vagamon via Pala" },
      { time: "17:25", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "17:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "17:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ponkunnam", note: "via Pala KSRTC Depot · To Ponkunnam via Pala" },
      { time: "18:25", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ponkunnam", note: "via Pala KSRTC Depot · To Ponkunnam via Pala" },
      { time: "19:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "𝗟𝗮𝘀𝘁 𝗯𝘂𝘀 𝘁𝗼𝘄𝗮𝗿𝗱𝘀 𝗣𝗮𝗹𝗮 𝗱𝗶𝗿𝗲𝗰𝘁𝗶𝗼𝗻", note: "via Pala KSRTC Depot · To 𝗟𝗮𝘀𝘁 𝗯𝘂𝘀 𝘁𝗼𝘄𝗮𝗿𝗱𝘀 𝗣𝗮𝗹𝗮 𝗱𝗶𝗿𝗲𝗰𝘁𝗶𝗼𝗻 via Pala" },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  {
    id: "koothattukulam",
    name: "Koothattukulam",
    short: "Koothattukulam",
    journeyMinsToKSRTC: 60,
    journeyMinsToKottaramattam: 60,
    departures: [
      { time: "07:48", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "07:50", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "10:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "12:00", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "15:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "15:35", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "18:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "18:10", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
{ time: "05:53", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~05:53 + diff)" },
      { time: "05:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~05:55 + diff)" },
      { time: "06:03", operator: "Devamatha", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~06:03 + diff)" },
      { time: "06:15", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~06:15 + diff)" },
      { time: "06:25", operator: "St.Thomas", type: "private", destination: "Kottayam", note: "via Pala, Kottayam" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~06:30 + diff)" },
      { time: "06:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~06:40 + diff)" },
      { time: "06:50", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~06:50 + diff)" },
      { time: "07:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Seethathodu", note: "via Pala,Seethathodu" },
      { time: "07:10", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~07:10 + diff)" },
      { time: "07:30", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~07:30 + diff)" },
      { time: "07:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pathanamthitta", note: "via Pala,Pathanamthitta" },
      { time: "07:45", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~07:45 + diff)" },
      { time: "07:55", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~07:55 + diff)" },
      { time: "07:57", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala, Kottayam" },
      { time: "08:15", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:15 + diff)" },
      { time: "08:25", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:25 + diff)" },
      { time: "08:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:30 + diff)" },
      { time: "08:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala,Kottayam" },
      { time: "08:40", operator: "Devamatha", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:40 + diff)" },
      { time: "08:53", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:53 + diff)" },
      { time: "08:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~08:55 + diff)" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala, Kottayam" },
      { time: "09:07", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: "via Pala, Kumily" },
      { time: "09:13", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~09:13 + diff)" },
      { time: "09:27", operator: "Allons", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~09:27 + diff)" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~09:30 + diff)" },
      { time: "09:45", operator: "Sivaparvathi", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~09:45 + diff)" },
      { time: "09:55", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~09:55 + diff)" },
      { time: "10:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:00 + diff)" },
      { time: "10:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:05 + diff)" },
      { time: "10:15", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:15 + diff)" },
      { time: "10:25", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:25 + diff)" },
      { time: "10:40", operator: "St thomas", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:40 + diff)" },
      { time: "10:42", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:42 + diff)" },
      { time: "10:50", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~10:50 + diff)" },
      { time: "11:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:00 + diff)" },
      { time: "11:10", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:10 + diff)" },
      { time: "11:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:20 + diff)" },
      { time: "11:32", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:32 + diff)" },
      { time: "11:40", operator: "Devamatha", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:40 + diff)" },
      { time: "11:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~11:45 + diff)" },
      { time: "12:05", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~12:05 + diff)" },
      { time: "12:20", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~12:20 + diff)" },
      { time: "12:30", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~12:30 + diff)" },
      { time: "12:50", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~12:50 + diff)" },
      { time: "12:52", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~12:52 + diff)" },
      { time: "13:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Mundakayam", note: "via Pala,Mundakayam" },
      { time: "13:15", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~13:15 + diff)" },
      { time: "13:35", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~13:35 + diff)" },
      { time: "13:35", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Pala", note: "via Pala" },
      { time: "13:45", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~13:45 + diff)" },
      { time: "13:47", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~13:47 + diff)" },
      { time: "14:00", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:00 + diff)" },
      { time: "14:08", operator: "Allons", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:08 + diff)" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:10 + diff)" },
      { time: "14:18", operator: "Sivaparvathi", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:18 + diff)" },
      { time: "14:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thekkady", note: "via Pala, Kumily,Thekkady" },
      { time: "14:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:30 + diff)" },
      { time: "14:45", operator: "Devamatha", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~14:45 + diff)" },
      { time: "14:47", operator: "Thusharam", type: "private", destination: "Thekkady", note: "via Pala, Kumily, Thekkady" },
      { time: "15:05", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~15:05 + diff)" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thulapalli", note: "via Pala, Erumely, Thulapalli" },
      { time: "15:17", operator: "St. Thomas", type: "private", destination: "Kottayam", note: "via Pala, Kottayam" },
      { time: "15:20", operator: "KMS", type: "private", destination: "Thulapalli", note: "via Erumely, Thulapalli" },
      { time: "15:22", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~15:22 + diff)" },
      { time: "15:25", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~15:25 + diff)" },
      { time: "15:45", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~15:45 + diff)" },
      { time: "15:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~15:50 + diff)" },
      { time: "16:05", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~16:05 + diff)" },
      { time: "16:07", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~16:07 + diff)" },
      { time: "16:30", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~16:30 + diff)" },
      { time: "16:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ranni", note: "via Erumely, Ranni" },
      { time: "16:42", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~16:42 + diff)" },
      { time: "16:53", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~16:53 + diff)" },
      { time: "16:55", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kattapana", note: "via Vagamon, Kattapana" },
      { time: "17:00", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~17:00 + diff)" },
      { time: "17:17", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~17:17 + diff)" },
      { time: "17:35", operator: "Devamatha", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~17:35 + diff)" },
      { time: "17:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~17:40 + diff)" },
      { time: "17:55", operator: "St Rocky's", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~17:55 + diff)" },
      { time: "17:57", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vagamon", note: "via Vagamon" },
      { time: "18:25", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Nechiphuzhoor (arr. ~18:25 + diff)" },
      { time: "18:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~18:30 + diff)" },
      { time: "18:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~18:35 + diff)" },
      { time: "18:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ponkunnam", note: "via Pala, Ponkunnam" },
      { time: "19:25", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ponkunnam", note: "via Pala, Ponkunnam" },
      { time: "20:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Nechiphuzhoor (arr. ~20:10 + diff)" },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  // IIITK GATE
  // ─────────────────────────────────────────────────────────────
  {
    id: "iiitk-gate",
    name: "IIIT Kottayam Gate",
    short: "Gate",
    journeyMinsToKSRTC: 18,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "From Ramapuram (takes 15 mins) · 15-20 mins to Pala KSRTC Depot", noWeekends: true },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  // NECHIPUZHOOR DEPARTURES (Onward KSRTC + Private & KSRTC to Pala)
  // ─────────────────────────────────────────────────────────────
  {
    id: "nechiphuzhoor",
    name: "Nechiphuzhoor",
    short: "Nechiphuzhoor",
    journeyMinsToKSRTC: 15,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "06:28", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Kottaramattom", note: "Round Trip Loop" },
      { time: "07:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "08:30", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Kottaramattom", note: "Round Trip Loop" },
      { time: "09:35", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "12:40", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Kottaramattom", note: "Round Trip Loop" },
      { time: "14:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "16:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Kottaramattom", note: "Round Trip Loop" },
      { time: "17:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Ramapuram", note: "Round Trip Loop" },
      { time: "06:28", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "06:38", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "06:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:00", operator: "St.Thomas", type: "private", destination: "Kottayam", note: "via Pala Kottaramattom · To Kottayam via Pala" },
      { time: "07:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "07:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "07:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "07:35", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Seethathodu", note: "via Pala KSRTC Depot · To Seethathodu via Pala" },
      { time: "07:45", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pathanamthitta", note: "via Pala KSRTC Depot · To Pathanamthitta via Pala" },
      { time: "08:20", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "08:32", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "08:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:00", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "09:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "09:15", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:28", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "09:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "via Pala KSRTC Depot · To Kottayam via Pala" },
      { time: "09:42", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: "via Pala KSRTC Depot · To Kumily via Pala" },
      { time: "09:48", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:02", operator: "Allons", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "10:20", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "10:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "10:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "10:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:00", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:15", operator: "St thomas", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:17", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "11:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "11:45", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "11:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "12:07", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:15", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "12:40", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "12:55", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:25", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:27", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "13:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Mundakayam", note: "via Pala KSRTC Depot · To Mundakayam via Pala" },
      { time: "13:50", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:10", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "14:20", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:22", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "14:35", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:43", operator: "Allons", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "14:53", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "14:55", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thekkady", note: "via Pala KSRTC Depot · To Thekkady via Pala" },
      { time: "15:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "15:20", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "15:22", operator: "Thusharam", type: "private", destination: "Thekkady", note: "via Pala Kottaramattom · To Thekkady via Pala" },
      { time: "15:40", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "15:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thulapalli", note: "via Pala KSRTC Depot · To Thulapalli via Pala" },
      { time: "15:52", operator: "St. Thomas", type: "private", destination: "Kottayam", note: "via Pala Kottaramattom · To Kottayam via Pala" },
      { time: "15:55", operator: "KMS", type: "private", destination: "Thulapalli", note: "via Pala Kottaramattom · To Thulapalli via Pala" },
      { time: "15:57", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "16:00", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:20", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "16:40", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "16:42", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "17:05", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "17:15", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ranni", note: "via Pala KSRTC Depot · To Ranni via Pala" },
      { time: "17:17", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "17:28", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kattapana", note: "via Pala KSRTC Depot · To Kattapana via Pala" },
      { time: "17:35", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "17:52", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "18:10", operator: "Devamatha", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "18:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "18:30", operator: "St. Rocky's", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "18:32", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vagamon", note: "via Pala KSRTC Depot · To Vagamon via Pala" },
      { time: "19:00", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via Pala Kottaramattom" },
      { time: "19:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "19:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via Pala KSRTC Depot" },
      { time: "19:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ponkunnam", note: "via Pala KSRTC Depot · To Ponkunnam via Pala" },
      { time: "20:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ponkunnam", note: "via Pala KSRTC Depot · To Ponkunnam via Pala" },
      { time: "20:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "𝗟𝗮𝘀𝘁 𝗯𝘂𝘀 𝘁𝗼𝘄𝗮𝗿𝗱𝘀 𝗣𝗮𝗹𝗮 𝗱𝗶𝗿𝗲𝗰𝘁𝗶𝗼𝗻", note: "via Pala KSRTC Depot · To 𝗟𝗮𝘀𝘁 𝗯𝘂𝘀 𝘁𝗼𝘄𝗮𝗿𝗱𝘀 𝗣𝗮𝗹𝗮 𝗱𝗶𝗿𝗲𝗰𝘁𝗶𝗼𝗻 via Pala" },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  // VALAVOOR DEPARTURES (To Pala Kottaramattam)
  // ─────────────────────────────────────────────────────────────
  {
    id: "valavoor",
    name: "Valavoor",
    short: "Valavoor",
    journeyMinsToKSRTC: 15,
    journeyMinsToKottaramattam: 8,
    departures: [
      { time: "05:15", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "Guruvayoor · Kozhikode" },
      { time: "05:50", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Koothattukulam", note: "Ernakulam · Amrutha Hospital" },
      { time: "05:55", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "06:00", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "Guruvayoor" },
      { time: "06:20", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "06:35", operator: "Edens", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "07:10", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "07:25", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "High Court" },
      { time: "07:40", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "08:10", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "08:15", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "08:30", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Vytilla" },
      { time: "08:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "08:40", operator: "Sreelakshmi", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "08:50", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "09:05", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "09:35", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "10:05", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "10:20", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "10:35", operator: "KSRTC SF", type: "ksrtc", busClass: "Ordinary", destination: "Thrissur", note: "Kozhikode" },
      { time: "10:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "11:05", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "11:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "11:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "12:15", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "13:00", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "13:20", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "13:30", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "13:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "13:55", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "14:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "15:00", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "15:35", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "16:00", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "16:10", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "16:15", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "16:25", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Palakkad" },
      { time: "16:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "16:50", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:05", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Ernakulam" },
      { time: "17:10", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:15", operator: "Kuzhithottu", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "17:35", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:55", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "18:00", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Kozhikode · Kannur" },
      { time: "18:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "18:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "19:05", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor - Last Bus" },
      { time: "06:45", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "07:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "Direct to Pala KSRTC Depot" },
      { time: "07:20", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "07:45", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "08:10", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "08:20", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "08:25", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Mundakkayam", note: " · Stops: Kanjirapally, Mundakkayam · Direct to Pala KSRTC Depot" },
      { time: "08:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: " · Stops: Kumily · Direct to Pala KSRTC Depot" },
      { time: "08:45", operator: "Shivaparvathy", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "Direct to Pala KSRTC Depot" },
      { time: "09:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattapana", note: " · Stops: Vagamon, Kattapana · Direct to Pala KSRTC Depot" },
      { time: "09:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Pala", note: " · Direct to Pala KSRTC Depot" },
      { time: "09:50", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "10:15", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "10:35", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "11:05", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "11:30", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "11:35", operator: "ST George", type: "private", destination: "Erattupetta", note: "Stops: Erattupetta · via KSRTC private stand (Pala Town)" },
      { time: "11:55", operator: "Kuzhithottu", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "00:25", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "00:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Pala", note: " · Direct to Pala KSRTC Depot" },
      { time: "00:45", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "13:15", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "13:30", operator: "Christin", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "14:00", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "14:15", operator: "Sreelakshmi", type: "private", destination: "Mundakkayam", note: "Stops: Ponkunnam, Mundakkayam · via KSRTC private stand (Pala Town)" },
      { time: "14:40", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "15:10", operator: "Sivaparvathy", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "15:35", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "16:00", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "16:30", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "16:50", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "17:03", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "IIIT Kottayam", note: "Stops: IIITK Gate · Direct to Pala KSRTC Depot" },
      { time: "17:10", operator: "Kunnumell", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "17:30", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "17:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ranni", note: " · Stops: Ranni · Direct to Pala KSRTC Depot" },
      { time: "18:05", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "18:25", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "18:50", operator: "Christuraj", type: "private", destination: "Pala", note: "via KSRTC private stand (Pala Town)" },
      { time: "18:52", operator: "St George", type: "private", destination: "Kanjirapally", note: "Stops: Erattupetta, Kanjirapally · via KSRTC private stand (Pala Town)" },
      { time: "19:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erumely", note: " · Stops: Ponnkunnam, Erumely · Direct to Pala KSRTC Depot" },
      { time: "20:10", operator: "Christin", type: "private", destination: "Erattupetta", note: "Stops: Erattupetta · via KSRTC private stand (Pala Town)" },
      { time: "20:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Pala", note: " · Last Bus valavoo to pala · Direct to Pala KSRTC Depot" },
      { time: "05:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kozhikode", note: " · Stops: Ernakulam, Guruvayoor, Kozhikode" },
      { time: "06:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam (Amrutha Hospital)", note: " · Stops: Koothattukulam, Ernakulam, Ernakulam (Amrutha Hospital)" },
      { time: "06:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: " · Stops: Thrissur" },
      { time: "06:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Guruvayoor", note: " · Stops: Vytilla, Guruvayoor" },
      { time: "06:35", operator: "St George", type: "private", destination: "Vyttila", note: "Stops: Vyttila" },
      { time: "06:50", operator: "Edens", type: "private", destination: "Vytilla", note: "Stops: Vytilla" },
      { time: "07:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "07:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "High Court", note: " · Stops: Vytilla, High Court" },
      { time: "07:55", operator: "Christuraj", type: "private", destination: "Piravom", note: "Stops: Piravom" },
      { time: "08:25", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "08:30", operator: "Christin", type: "private", destination: "Vytilla", note: "Stops: Vytilla" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vytilla", note: " · Stops: Vytilla" },
      { time: "08:45", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "08:55", operator: "Sreelakshmi", type: "private", destination: "Vyttila", note: "Stops: Vyttila" },
      { time: "09:05", operator: "St Mary", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "09:20", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "09:50", operator: "Sivaparvathy", type: "private", destination: "Vaikom", note: "Stops: Vaikom" },
      { time: "10:20", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "10:35", operator: "St Mary", type: "private", destination: "Piravom", note: "Stops: piravom" },
      { time: "10:50", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kozhikode", note: " · Stops: Thrissur, Kozhikode" },
      { time: "11:00", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "11:20", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "11:35", operator: "Christuraj", type: "private", destination: "Piravom", note: "Stops: Piravom" },
      { time: "00:05", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "00:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: " · Stops: Thrissur" },
      { time: "13:15", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "13:35", operator: "St Mary", type: "private", destination: "Piravom", note: "Stops: Piravom" },
      { time: "13:45", operator: "St George", type: "private", destination: "Vyttila", note: "Stops: Vyttila" },
      { time: "14:05", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: " · Stops: Thrissur" },
      { time: "14:45", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "15:15", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "15:50", operator: "Christuraj", type: "private", destination: "Piravom", note: "Stops: Piravom" },
      { time: "16:15", operator: "Christin", type: "private", destination: "Vytilla", note: "Stops: Vytilla" },
      { time: "16:25", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "16:30", operator: "Sivaparvathy", type: "private", destination: "Vaikom", note: "Stops: Vaikom" },
      { time: "16:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Palakkad", note: " · Stops: Thrissur, Palakkad" },
      { time: "16:45", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "17:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: " · Stops: Ernakulam" },
      { time: "17:25", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "17:30", operator: "Kuzhithottu", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "17:50", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "Stops: Koothattukulam" },
      { time: "18:10", operator: "St Mary", type: "private", destination: "Piravom", note: "Stops: Piravom" },
      { time: "18:15", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kannur", note: " · Stops: Thrissur, Kozhikode, Kannur" },
      { time: "18:45", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "19:00", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Stops: Uzhavoor" },
      { time: "19:20", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "Last Bus · Stops: Uzhavoor" },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  
  // ─────────────────────────────────────────────────────────────
  // VAGAMON DEPARTURES
  // ─────────────────────────────────────────────────────────────
  {
    id: "vagamon",
    name: "Vagamon",
    short: "Vagamon",
    journeyMinsToKSRTC: 90,
    journeyMinsToKottaramattam: 90,
    departures: [
      { time: "05:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "06:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Aluva", note: " · Stops: Pullikkanam, Thodupuzha" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vaytila Hub", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "06:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "06:45", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "06:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "D.C College", note: " · Stops: Pullikkanam, Moolamattom" },
      { time: "07:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Alappuzha", note: " · Stops: Erattupetta, Kottayam" },
      { time: "07:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Kanjar, Pullikkanam" },
      { time: "07:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "07:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "08:00", operator: "SIYAMOL", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: " · Stops: Pullikkanam, Thodupuzha" },
      { time: "08:02", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Uluppuni", note: " · Stops: Kanjar" },
      { time: "08:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: " · Stops: Theekoi, Erattupetta" },
      { time: "08:30", operator: "VICTORIA", type: "private", destination: "Thodupuzha", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "08:30", operator: "JAINARY", type: "private", destination: "Thopramkudy", note: "Stops: Upputhara, Kattappana" },
      { time: "08:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: " · Stops: Elappara, Peermade" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "08:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Peermade", note: " · Stops: Elappara, Kumily" },
      { time: "09:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Anaikkampoil", note: " · Stops: Thrissur, Kozhikode" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "09:55", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "10:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "CUMBUM", note: " · Stops: Elappara, Cumbum" },
      { time: "10:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "10:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Elappara, Kumily" },
      { time: "10:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "11:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "11:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "11:55", operator: "MUBARAK", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "12:00", operator: "VICTORIA", type: "private", destination: "Pullikkanam", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "12:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pasuppara", note: " · Stops: Valakodu, Upputhara" },
      { time: "12:05", operator: "ALPHONSA", type: "private", destination: "Medical College", note: "Stops: Pala, Ettumanoor" },
      { time: "12:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "12:30", operator: "VICTORIA", type: "private", destination: "Nedumkandam", note: "Stops: Upputhara, Kattappana" },
      { time: "12:55", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "12:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "13:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "13:30", operator: "VICTORIA", type: "private", destination: "Thodupuzha", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "13:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "13:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "13:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Pullikkanam, Kanjar" },
      { time: "14:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "14:40", operator: "SIYAMOL", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "14:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "14:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: " · Stops: Erattupetta, Pala" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "16:00", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "16:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Pullikkanam, Moolamattom" },
      { time: "16:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erattupetta", note: " · Stops: Vellikulam, Theekoi" },
      { time: "16:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "16:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thiruvananthapuram", note: " · Stops: Pala, Kottayam" },
      { time: "17:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: " · Stops: Elappara, Peermade" },
      { time: "17:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Moolamattom", note: " · Stops: Pullikkanam" },
      { time: "17:30", operator: "GREENLINE", type: "private", destination: "BANGALORE / CHENNAI", note: "Stops: Booking only" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Dindigul, Salem", note: "" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "17:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "17:45", operator: "SIYAMOL", type: "private", destination: "Narakakkanam", note: "Stops: Kanjar" },
      { time: "17:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "18:15", operator: "ALPHONSA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "18:30", operator: "ALPHONSA", type: "private", destination: "Erattupetta", note: "Stops: Vellikulam, Theekoi" },
      { time: "18:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Erattupetta", note: " · Stops: Theekoi, Erattupetta" },
      { time: "18:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "THENI", note: " · Stops: Kattappana, Cumbum" },
      { time: "19:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pasuppara", note: " · Stops: Valakodu, Upputhara" },
      { time: "19:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "20:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "D.C College", note: " · Stops: Kanjar, Pullikkanam" },
      { time: "21:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
    ],
  },

  // ─────────────────────────────────────────────────────────────
  // PALA DEPARTURES (To Valavoor, Nechiphuzhoor, & Onward KSRTC Termini)
  // ─────────────────────────────────────────────────────────────
  {
    id: "pala",
    name: "Pala",
    short: "Pala",
    journeyMinsToKSRTC: 0,
    journeyMinsToKottaramattam: 0,
    departures: [
      { time: "06:45", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "06:50", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "08:50", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "09:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "13:00", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "14:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "16:35", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "17:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "05:00", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "Guruvayoor · Kozhikode" },
      { time: "05:35", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Koothattukulam", note: "Ernakulam · Amrutha Hospital" },
      { time: "05:40", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "05:45", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "Guruvayoor" },
      { time: "06:05", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "06:20", operator: "Edens", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "06:55", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "07:10", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "High Court" },
      { time: "07:25", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "07:55", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "08:00", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "08:15", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Vytilla" },
      { time: "08:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "08:25", operator: "Sreelakshmi", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "08:35", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "08:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "09:20", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "09:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "10:05", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "10:20", operator: "KSRTC SF", type: "ksrtc", busClass: "Ordinary", destination: "Thrissur", note: "Kozhikode" },
      { time: "10:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "10:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "11:05", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "11:35", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "12:00", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "12:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "13:05", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "13:15", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "13:35", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "13:40", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "14:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "14:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "15:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "15:45", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "15:55", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "16:00", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "16:10", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Palakkad" },
      { time: "16:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "16:35", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "16:50", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Ernakulam" },
      { time: "16:55", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:00", operator: "Kuzhithottu", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "17:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:40", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "17:45", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Kozhikode · Kannur" },
      { time: "18:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "18:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "18:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor - Last Bus" },
{ time: "00:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thrissur", note: "via Valavoor (arr. ~00:30) · From Pala KSRTC Depot" },
{ time: "05:00", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Anaikatti", note: "via Nechiphuzhoor & Angamaly (Airport)" },
      { time: "05:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kozhikode", note: "via Valavoor (arr. ~05:30) · From Pala KSRTC Depot" },
      { time: "05:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam (Amrutha Hospital)", note: "via Valavoor (arr. ~06:05) · From Pala KSRTC Depot" },
      { time: "05:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thrissur", note: "via Valavoor (arr. ~06:10) · From Pala KSRTC Depot" },
      { time: "06:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Guruvayoor", note: "via Valavoor (arr. ~06:15) · From Pala KSRTC Depot" },
      { time: "06:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~06:25)" },
      { time: "06:20", operator: "St George", type: "private", destination: "Vyttila", note: "via Valavoor (arr. ~06:35) · Departs from Kottaramattam (via Pala Town)" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "via Nechiphuzhoor (arr. ~06:45)" },
      { time: "06:35", operator: "Edens", type: "private", destination: "Vytilla", note: "via Valavoor (arr. ~06:50) · Departs from Kottaramattam (via Pala Town)" },
      { time: "07:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~07:15)" },
      { time: "07:05", operator: "Devamatha", type: "private", destination: "Nechiphuzhoor", note: "Direct private service" },
      { time: "07:10", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Porikallor", note: "via Nechiphuzhoor (arr. ~07:25)" },
      { time: "07:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Koothattukulam", note: "via Valavoor (arr. ~07:25) · From Pala KSRTC Depot" },
      { time: "07:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~07:35)" },
      { time: "07:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "High Court", note: "via Valavoor (arr. ~07:40) · From Pala KSRTC Depot" },
      { time: "07:30", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "07:35", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~07:50)" },
      { time: "07:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "via Nechiphuzhoor (arr. ~07:55)" },
      { time: "07:40", operator: "Christuraj", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~07:55) · Departs from Kottaramattam (via Pala Town)" },
      { time: "07:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~08:05)" },
      { time: "08:00", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kozhikode", note: "via Nechiphuzhoor (arr. ~08:15)" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Seethathode", note: "From Koothattukulam (arr. ~08:00)" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vaytila Hub", note: "From Vagamon (arr. ~08:00) · Departs from Pala KSRTC Depot" },
      { time: "08:10", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~08:25) · Departs from Kottaramattam (via Pala Town)" },
      { time: "08:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~08:10) · Departs from Pala KSRTC Depot" },
      { time: "08:15", operator: "Christin", type: "private", destination: "Vytilla", note: "via Valavoor (arr. ~08:30) · Departs from Kottaramattam (via Pala Town)" },
      { time: "08:20", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "08:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~08:45)" },
      { time: "08:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "via Valavoor (arr. ~08:45) · From Pala KSRTC Depot" },
      { time: "08:30", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~08:45) · Departs from Kottaramattam (via Pala Town)" },
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "08:40", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Pathanamthitta", note: "From Koothattukulam (arr. ~08:40)" },
      { time: "08:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Mundakkayam", note: "From Valavoor (arr. ~08:40)" },
      { time: "08:40", operator: "Sreelakshmi", type: "private", destination: "Vyttila", note: "via Valavoor (arr. ~08:55) · Departs from Kottaramattam (via Pala Town)" },
      { time: "08:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Alappuzha", note: "From Vagamon (arr. ~08:40) · Departs from Pala KSRTC Depot" },
      { time: "08:45", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kumily", note: "From Valavoor (arr. ~08:45)" },
      { time: "08:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "IIITK Gate", note: "From Pala KSRTC Depot (takes 15-20 mins)" },
      { time: "08:50", operator: "St Mary", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~09:05) · Departs from Kottaramattam (via Pala Town)" },
      { time: "09:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~09:15)" },
      { time: "09:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Mundakayam", note: "From Koothattukulam (arr. ~09:00)" },
      { time: "09:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~09:00) · Departs from Pala KSRTC Depot" },
      { time: "09:05", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "09:05", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~09:20) · Departs from Kottaramattam (via Pala Town)" },
      { time: "09:20", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "09:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattapana", note: "From Valavoor (arr. ~09:25)" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~09:45)" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~09:30) · Departs from Pala KSRTC Depot" },
      { time: "09:35", operator: "Sivaparvathy", type: "private", destination: "Vaikom", note: "via Valavoor (arr. ~09:50) · Departs from Kottaramattam (via Pala Town)" },
      { time: "09:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~10:05)" },
      { time: "10:00", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "10:00", operator: "Devamatha", type: "private", destination: "Nechiphuzhoor", note: "Direct private service" },
      { time: "10:05", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~10:20) · Departs from Kottaramattam (via Pala Town)" },
      { time: "10:10", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "10:10", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kumily", note: "From Koothattukulam (arr. ~10:10)" },
      { time: "10:15", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~10:30)" },
      { time: "10:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~10:15) · Departs from Pala KSRTC Depot" },
      { time: "10:20", operator: "St Mary", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~10:35) · Departs from Kottaramattam (via Pala Town)" },
      { time: "10:35", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "10:35", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kozhikode", note: "via Valavoor (arr. ~10:50) · From Pala KSRTC Depot" },
      { time: "10:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~10:55)" },
      { time: "10:45", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~11:00) · Departs from Kottaramattam (via Pala Town)" },
      { time: "10:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Anaikkampoil", note: "From Vagamon (arr. ~10:45) · Departs from Pala KSRTC Depot" },
      { time: "10:50", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "11:05", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~11:20) · Departs from Kottaramattam (via Pala Town)" },
      { time: "11:10", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "11:15", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~11:30)" },
      { time: "11:20", operator: "Christuraj", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~11:35) · Departs from Kottaramattam (via Pala Town)" },
      { time: "11:35", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "11:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~11:40) · Departs from Pala KSRTC Depot" },
      { time: "11:50", operator: "ST George", type: "private", destination: "Erattupetta", note: "From Valavoor (arr. ~11:50) · Departs from Kottaramattam (via Pala Town)" },
      { time: "12:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~12:25)" },
      { time: "12:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~12:55)" },
      { time: "12:50", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "12:50", operator: "Devamatha", type: "private", destination: "Nechiphuzhoor", note: "Direct private service" },
      { time: "12:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~12:50) · Departs from Pala KSRTC Depot" },
      { time: "13:00", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~13:15) · Departs from Kottaramattam (via Pala Town)" },
      { time: "13:10", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "13:15", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~13:30)" },
      { time: "13:20", operator: "St Mary", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~13:35) · Departs from Kottaramattam (via Pala Town)" },
      { time: "13:30", operator: "St George", type: "private", destination: "Vyttila", note: "via Valavoor (arr. ~13:45) · Departs from Kottaramattam (via Pala Town)" },
      { time: "13:35", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "13:35", operator: "ALPHONSA", type: "private", destination: "Medical College", note: "From Vagamon (arr. ~13:35) · Departs from Kottaramattam (via Pala Town)" },
      { time: "13:50", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~14:05) · Departs from Kottaramattam (via Pala Town)" },
      { time: "13:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thrissur", note: "via Valavoor (arr. ~14:10) · From Pala KSRTC Depot" },
      { time: "14:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~14:00) · Departs from Pala KSRTC Depot" },
      { time: "14:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~14:35)" },
      { time: "14:25", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "14:30", operator: "Sreelakshmi", type: "private", destination: "Mundakkayam", note: "From Valavoor (arr. ~14:30) · Departs from Kottaramattam (via Pala Town)" },
      { time: "14:30", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~14:45) · Departs from Kottaramattam (via Pala Town)" },
      { time: "14:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~14:55)" },
      { time: "15:00", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "15:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~15:15)" },
      { time: "15:00", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~15:15) · Departs from Kottaramattam (via Pala Town)" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~15:25)" },
      { time: "15:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~15:20) · Departs from Pala KSRTC Depot" },
      { time: "15:25", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "15:25", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~15:40)" },
      { time: "15:35", operator: "Christuraj", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~15:50) · Departs from Kottaramattam (via Pala Town)" },
      { time: "15:55", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~16:10)" },
      { time: "16:00", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "16:00", operator: "Devamatha", type: "private", destination: "Nechiphuzhoor", note: "Direct private service" },
      { time: "16:00", operator: "Christin", type: "private", destination: "Vytilla", note: "via Valavoor (arr. ~16:15) · Departs from Kottaramattam (via Pala Town)" },
      { time: "16:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~16:00) · Departs from Pala KSRTC Depot" },
      { time: "16:10", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "16:10", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~16:25) · Departs from Kottaramattam (via Pala Town)" },
      { time: "16:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Porikallor", note: "via Nechiphuzhoor (arr. ~16:30)" },
      { time: "16:15", operator: "Sivaparvathy", type: "private", destination: "Vaikom", note: "via Valavoor (arr. ~16:30) · Departs from Kottaramattam (via Pala Town)" },
      { time: "16:20", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "16:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Palakkad", note: "via Valavoor (arr. ~16:40) · From Pala KSRTC Depot" },
      { time: "16:30", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~16:45) · Departs from Kottaramattam (via Pala Town)" },
      { time: "16:35", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "16:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "From Vagamon (arr. ~16:40) · Departs from Pala KSRTC Depot" },
      { time: "16:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Koothattukulam", note: "via Valavoor (arr. ~17:05) · From Pala KSRTC Depot" },
      { time: "16:55", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vyttila", note: "via Nechiphuzhoor (arr. ~17:10)" },
      { time: "17:00", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Valavoor (arr. ~17:20) · From Pala KSRTC Depot" },
      { time: "17:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~17:25)" },
      { time: "17:10", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~17:25) · Departs from Kottaramattam (via Pala Town)" },
      { time: "17:15", operator: "Kuzhithottu", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~17:30) · Departs from Kottaramattam (via Pala Town)" },
      { time: "17:20", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "17:35", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~17:50) · Departs from Kottaramattam (via Pala Town)" },
      { time: "17:45", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "17:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Uzhavoor", note: "via Nechiphuzhoor (arr. ~18:05)" },
      { time: "17:55", operator: "St Mary", type: "private", destination: "Piravom", note: "via Valavoor (arr. ~18:10) · Departs from Kottaramattam (via Pala Town)" },
      { time: "18:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ranni", note: "From Valavoor (arr. ~18:00)" },
      { time: "18:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kannur", note: "via Valavoor (arr. ~18:15) · From Pala KSRTC Depot" },
      { time: "18:10", operator: "Christaraju", type: "private", destination: "Valavoor", note: "15-20 mins to Valavoor" },
      { time: "18:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "via Nechiphuzhoor (arr. ~18:25)" },
      { time: "18:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thiruvananthapuram", note: "From Vagamon (arr. ~18:20) · Departs from Pala KSRTC Depot" },
      { time: "18:30", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~18:45) · Departs from Kottaramattam (via Pala Town)" },
      { time: "18:40", operator: "Christaraju", type: "private", destination: "Valavoor", note: "Last Christaraju to Valavoor" },
      { time: "18:45", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~19:00) · Departs from Kottaramattam (via Pala Town)" },
      { time: "19:05", operator: "Christuraj", type: "private", destination: "Uzhavoor", note: "via Valavoor (arr. ~19:20) · Departs from Kottaramattam (via Pala Town)" },
      { time: "19:07", operator: "St George", type: "private", destination: "Kanjirapally", note: "From Valavoor (arr. ~19:07) · Departs from Kottaramattam (via Pala Town)" },
      { time: "19:10", operator: "Devamatha", type: "private", destination: "Nechiphuzhoor", note: "Direct private service" },
      { time: "19:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~19:10) · Departs from Pala KSRTC Depot" },
      { time: "19:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Koothattukulam", note: "via Nechiphuzhoor (arr. ~19:45)" },
      { time: "19:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erumely", note: "From Valavoor (arr. ~19:55)" },
      { time: "20:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Nechiphuzhoor", note: "Last KSRTC service today" },
      { time: "20:25", operator: "Christin", type: "private", destination: "Erattupetta", note: "From Valavoor (arr. ~20:25) · Departs from Kottaramattam (via Pala Town)" },
      { time: "23:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: "From Vagamon (arr. ~23:00) · Departs from Pala KSRTC Depot" },
      { time: "23:50", operator: "Christuraj", type: "private", destination: "Koothattukulam", note: "via Valavoor (arr. ~00:05) · Departs from Kottaramattam (via Pala Town)" },
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // HIGH COURT
  // ─────────────────────────────────────────────────────────────
  {
    id: "high-court",
    name: "High Court",
    short: "High Court",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VYTILLA
  // ─────────────────────────────────────────────────────────────
  {
    id: "vytilla",
    name: "Vytilla",
    short: "Vytilla",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KANJIRAPALLY
  // ─────────────────────────────────────────────────────────────
  {
    id: "kanjirapally",
    name: "Kanjirapally",
    short: "Kanjirapally",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VYTTILA
  // ─────────────────────────────────────────────────────────────
  {
    id: "vyttila",
    name: "Vyttila",
    short: "Vyttila",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // RANNI
  // ─────────────────────────────────────────────────────────────
  {
    id: "ranni",
    name: "Ranni",
    short: "Ranni",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VAGAMON
  // ─────────────────────────────────────────────────────────────
  {
    id: "vagamon",
    name: "Vagamon",
    short: "Vagamon",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "05:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "06:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Aluva", note: " · Stops: Pullikkanam, Thodupuzha" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vaytila Hub", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "06:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "06:40", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "06:45", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "06:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "D.C College", note: " · Stops: Pullikkanam, Moolamattom" },
      { time: "07:10", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Alappuzha", note: " · Stops: Erattupetta, Kottayam" },
      { time: "07:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Kanjar, Pullikkanam" },
      { time: "07:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "07:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "08:00", operator: "SIYAMOL", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: " · Stops: Pullikkanam, Thodupuzha" },
      { time: "08:02", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Uluppuni", note: " · Stops: Kanjar" },
      { time: "08:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: " · Stops: Theekoi, Erattupetta" },
      { time: "08:30", operator: "VICTORIA", type: "private", destination: "Thodupuzha", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "08:30", operator: "JAINARY", type: "private", destination: "Thopramkudy", note: "Stops: Upputhara, Kattappana" },
      { time: "08:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: " · Stops: Elappara, Peermade" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "08:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "08:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "09:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Peermade", note: " · Stops: Elappara, Kumily" },
      { time: "09:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Anaikkampoil", note: " · Stops: Thrissur, Kozhikode" },
      { time: "09:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "09:55", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "10:05", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "CUMBUM", note: " · Stops: Elappara, Cumbum" },
      { time: "10:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "10:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Elappara, Kumily" },
      { time: "10:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "11:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "11:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "11:55", operator: "MUBARAK", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "12:00", operator: "VICTORIA", type: "private", destination: "Pullikkanam", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "12:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pasuppara", note: " · Stops: Valakodu, Upputhara" },
      { time: "12:05", operator: "ALPHONSA", type: "private", destination: "Medical College", note: "Stops: Pala, Ettumanoor" },
      { time: "12:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "12:30", operator: "VICTORIA", type: "private", destination: "Nedumkandam", note: "Stops: Upputhara, Kattappana" },
      { time: "12:55", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "12:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "13:15", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "13:30", operator: "VICTORIA", type: "private", destination: "Thodupuzha", note: "Stops: Pullikkanam, Moolamattom" },
      { time: "13:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "13:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "13:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "14:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Pullikkanam, Kanjar" },
      { time: "14:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala" },
      { time: "14:40", operator: "SIYAMOL", type: "private", destination: "Kumily", note: "Stops: Elappara, Peermade" },
      { time: "14:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "14:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pullikkanam", note: " · Stops: Pullikkanam" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: " · Stops: Erattupetta, Pala" },
      { time: "15:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "16:00", operator: "VICTORIA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "16:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Thodupuzha", note: " · Stops: Pullikkanam, Moolamattom" },
      { time: "16:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erattupetta", note: " · Stops: Vellikulam, Theekoi" },
      { time: "16:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "16:50", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thiruvananthapuram", note: " · Stops: Pala, Kottayam" },
      { time: "17:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: " · Stops: Elappara, Peermade" },
      { time: "17:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "08:38", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Ramapuram", note: "From Pala (08:20)", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Moolamattom", note: " · Stops: Pullikkanam" },
      { time: "17:30", operator: "GREENLINE", type: "private", destination: "BANGALORE / CHENNAI", note: "Stops: Booking only" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Dindigul, Salem", note: "" },
      { time: "17:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Valakodu, Upputhara" },
      { time: "17:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
      { time: "17:45", operator: "SIYAMOL", type: "private", destination: "Narakakkanam", note: "Stops: Kanjar" },
      { time: "17:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kattappana", note: " · Stops: Elappara, Peermade" },
      { time: "18:15", operator: "ALPHONSA", type: "private", destination: "Elappara", note: "Stops: Ramakkal, Kumily" },
      { time: "18:30", operator: "ALPHONSA", type: "private", destination: "Erattupetta", note: "Stops: Vellikulam, Theekoi" },
      { time: "18:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Erattupetta", note: " · Stops: Theekoi, Erattupetta" },
      { time: "18:45", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "THENI", note: " · Stops: Kattappana, Cumbum" },
      { time: "19:15", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pasuppara", note: " · Stops: Valakodu, Upputhara" },
      { time: "19:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Elappara", note: " · Stops: Ramakkal, Kumily" },
      { time: "20:10", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "D.C College", note: " · Stops: Kanjar, Pullikkanam" },
      { time: "21:30", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kottayam", note: " · Stops: Erattupetta, Pala KSRTC Depot" },
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VAIKOM
  // ─────────────────────────────────────────────────────────────
  {
    id: "vaikom",
    name: "Vaikom",
    short: "Vaikom",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // UZHAVOOR
  // ─────────────────────────────────────────────────────────────
  {
    id: "uzhavoor",
    name: "Uzhavoor",
    short: "Uzhavoor",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "05:25", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Ernakulam", note: "Guruvayoor · Kozhikode" },
      { time: "06:00", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Koothattukulam", note: "Ernakulam · Amrutha Hospital" },
      { time: "06:05", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "06:10", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "Guruvayoor" },
      { time: "06:30", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "06:45", operator: "Edens", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "07:20", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "07:35", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Vytilla", note: "High Court" },
      { time: "07:50", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "08:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "08:25", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "08:40", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Vytilla" },
      { time: "08:40", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "08:50", operator: "Sreelakshmi", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "09:00", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "09:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "09:45", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "10:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "10:30", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "10:45", operator: "KSRTC SF", type: "ksrtc", busClass: "Ordinary", destination: "Thrissur", note: "Kozhikode" },
      { time: "10:55", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "11:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "11:30", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "12:00", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "12:25", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "13:10", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "13:30", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "13:40", operator: "St George", type: "private", busClass: "Ordinary", destination: "Vyttila" },
      { time: "14:00", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "14:05", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur" },
      { time: "14:40", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "15:10", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "15:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "16:10", operator: "Christin", type: "private", busClass: "Ordinary", destination: "Vytilla" },
      { time: "16:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "16:25", operator: "Sivaparvathy", type: "private", busClass: "Ordinary", destination: "Vaikom" },
      { time: "16:35", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Palakkad" },
      { time: "16:40", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:00", operator: "KSRTC", type: "ksrtc", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:15", operator: "KSRTC LS", type: "ksrtc", busClass: "LS", destination: "Ernakulam" },
      { time: "17:20", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "17:25", operator: "Kuzhithottu", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "17:45", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Koothattukulam" },
      { time: "18:05", operator: "St Mary", type: "private", busClass: "Ordinary", destination: "Piravom" },
      { time: "18:10", operator: "KSRTC FP", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Kozhikode · Kannur" },
      { time: "18:40", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "18:55", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor" },
      { time: "19:15", operator: "Christuraj", type: "private", busClass: "Ordinary", destination: "Uzhavoor - Last Bus" },
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ERUMELY
  // ─────────────────────────────────────────────────────────────
  {
    id: "erumely",
    name: "Erumely",
    short: "Erumely",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ERNAKULAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "ernakulam",
    name: "Ernakulam",
    short: "Ernakulam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // AMRUTHA HOSPITAL
  // ─────────────────────────────────────────────────────────────
  {
    id: "amrutha-hospital",
    name: "Ernakulam (Amrutha Hospital)",
    short: "Ernakulam (Amrutha Hospital)",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // PONKUNNAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "ponkunnam",
    name: "Ponkunnam",
    short: "Ponkunnam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },

  // ─────────────────────────────────────────────────────────────
  // KANNUR
  // ─────────────────────────────────────────────────────────────
  {
    id: "kannur",
    name: "Kannur",
    short: "Kannur",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KUMILY
  // ─────────────────────────────────────────────────────────────
  {
    id: "kumily",
    name: "Kumily",
    short: "Kumily",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THRISSUR
  // ─────────────────────────────────────────────────────────────
  {
    id: "thrissur",
    name: "Thrissur",
    short: "Thrissur",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // MUNDAKKAYAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "mundakkayam",
    name: "Mundakkayam",
    short: "Mundakkayam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KOZHIKODE
  // ─────────────────────────────────────────────────────────────
  {
    id: "kozhikode",
    name: "Kozhikode",
    short: "Kozhikode",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // PIRAVOM
  // ─────────────────────────────────────────────────────────────
  {
    id: "piravom",
    name: "Piravom",
    short: "Piravom",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // GURUVAYOOR
  // ─────────────────────────────────────────────────────────────
  {
    id: "guruvayoor",
    name: "Guruvayoor",
    short: "Guruvayoor",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KATTAPANA
  // ─────────────────────────────────────────────────────────────
  {
    id: "kattapana",
    name: "Kattapana",
    short: "Kattapana",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ERATTUPETTA
  // ─────────────────────────────────────────────────────────────
  {
    id: "erattupetta",
    name: "Erattupetta",
    short: "Erattupetta",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ETTUMANOOR
  // ─────────────────────────────────────────────────────────────
  {
    id: "ettumanoor",
    name: "Ettumanoor",
    short: "Ettumanoor",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THEEKOI
  // ─────────────────────────────────────────────────────────────
  {
    id: "theekoi",
    name: "Theekoi",
    short: "Theekoi",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VELLIKULAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "vellikulam",
    name: "Vellikulam",
    short: "Vellikulam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KOTTAYAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "kottayam",
    name: "Kottayam",
    short: "Kottayam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ALAPPUZHA
  // ─────────────────────────────────────────────────────────────
  {
    id: "alappuzha",
    name: "Alappuzha",
    short: "Alappuzha",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ALUVA
  // ─────────────────────────────────────────────────────────────
  {
    id: "aluva",
    name: "Aluva",
    short: "Aluva",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ANAIKKAMPOIL
  // ─────────────────────────────────────────────────────────────
  {
    id: "anaikkampoil",
    name: "Anaikkampoil",
    short: "Anaikkampoil",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // BANGALORE / CHENNAI
  // ─────────────────────────────────────────────────────────────
  {
    id: "bangalore-/-chennai",
    name: "Bangalore / Chennai",
    short: "Bangalore / Chennai",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // CUMBUM
  // ─────────────────────────────────────────────────────────────
  {
    id: "cumbum",
    name: "Cumbum",
    short: "Cumbum",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // DINDIGUL, SALEM
  // ─────────────────────────────────────────────────────────────
  {
    id: "dindigul,-salem",
    name: "Dindigul, Salem",
    short: "Dindigul, Salem",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ELAPPARA
  // ─────────────────────────────────────────────────────────────
  {
    id: "elappara",
    name: "Elappara",
    short: "Elappara",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KANJAR
  // ─────────────────────────────────────────────────────────────
  {
    id: "kanjar",
    name: "Kanjar",
    short: "Kanjar",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // KATTAPPANA
  // ─────────────────────────────────────────────────────────────
  {
    id: "kattappana",
    name: "Kattappana",
    short: "Kattappana",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // MOOLAMATTOM
  // ─────────────────────────────────────────────────────────────
  {
    id: "moolamattom",
    name: "Moolamattom",
    short: "Moolamattom",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // NARAKAKKANAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "narakakkanam",
    name: "Narakakkanam",
    short: "Narakakkanam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // NEDUMKANDAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "nedumkandam",
    name: "Nedumkandam",
    short: "Nedumkandam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // PASUPPARA
  // ─────────────────────────────────────────────────────────────
  {
    id: "pasuppara",
    name: "Pasuppara",
    short: "Pasuppara",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // PEERMADE
  // ─────────────────────────────────────────────────────────────
  {
    id: "peermade",
    name: "Peermade",
    short: "Peermade",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // PULLIKKANAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "pullikkanam",
    name: "Pullikkanam",
    short: "Pullikkanam",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // RAMAKKAL
  // ─────────────────────────────────────────────────────────────
  {
    id: "ramakkal",
    name: "Ramakkal",
    short: "Ramakkal",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THENI
  // ─────────────────────────────────────────────────────────────
  {
    id: "theni",
    name: "Theni",
    short: "Theni",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THIRUVANANTHAPURAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "thiruvananthapuram",
    name: "Thiruvananthapuram",
    short: "Thiruvananthapuram",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THODUPUZHA
  // ─────────────────────────────────────────────────────────────
  {
    id: "thodupuzha",
    name: "Thodupuzha",
    short: "Thodupuzha",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // THOPRAMKUDY
  // ─────────────────────────────────────────────────────────────
  {
    id: "thopramkudy",
    name: "Thopramkudy",
    short: "Thopramkudy",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // ULUPPUNI
  // ─────────────────────────────────────────────────────────────
  {
    id: "uluppuni",
    name: "Uluppuni",
    short: "Uluppuni",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // UPPUTHARA
  // ─────────────────────────────────────────────────────────────
  {
    id: "upputhara",
    name: "Upputhara",
    short: "Upputhara",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VALAKODU
  // ─────────────────────────────────────────────────────────────
  {
    id: "valakodu",
    name: "Valakodu",
    short: "Valakodu",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // VAYTILA HUB
  // ─────────────────────────────────────────────────────────────
  {
    id: "vaytila-hub",
    name: "Vaytila Hub",
    short: "Vaytila Hub",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "00:00", operator: "Enquiry", type: "ksrtc", busClass: "LS", destination: "Unknown", note: "For full schedule timings, please contact KSRTC/Private enquiry." }
    ],
  },
  // ─────────────────────────────────────────────────────────────
  // RAMAPURAM
  // ─────────────────────────────────────────────────────────────
  {
    id: "ramapuram",
    name: "Ramapuram",
    short: "Ramapuram",
    journeyMinsToKSRTC: 5,
    journeyMinsToKottaramattam: 5,
    departures: [
      { time: "05:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Thrissur, Aanakkatti" },
      { time: "06:00", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Thrissur", note: "Thrissur, Kozhikode" },
      { time: "06:15", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "07:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Koothattukulam", note: "Round Trip Loop" },
      { time: "07:25", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Seethathode", note: "Seethathode" },
      { time: "07:30", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Thrissur", note: "Thrissur, Kozhikode, Sultan Batheri" },
      { time: "07:40", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: "Ernakulam" },
      { time: "08:00", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pathanamthitta", note: "Pathanamthitta" },
      { time: "08:20", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "08:20", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Thrissur", note: "Thrissur, Kozhikode" },
      { time: "08:55", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: "Ernakulam" },
      { time: "09:20", operator: "Thusharam", type: "private", busClass: "Private", destination: "Vyttila", note: "Vyttila" },
      { time: "09:50", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Koothattukulam", note: "Round Trip Loop" },
      { time: "12:30", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "14:35", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Koothattukulam", note: "Round Trip Loop" },
      { time: "14:45", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Kumily", note: "Kumily/Thekkady" },
      { time: "15:07", operator: "Thusharam", type: "private", busClass: "Private", destination: "Kumily", note: "Kumily/Thekkady" },
      { time: "15:35", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erumely", note: "Erumely/Thulapally" },
      { time: "16:05", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Nechiphuzhoor", note: "Round Trip Loop" },
      { time: "16:30", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Thrissur", note: "Thrissur, Kozhikode, Perikkalloor" },
      { time: "16:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Pala", note: "via IIITK Gate", noWeekends: true },
      { time: "17:05", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Erumely", note: "Erumely/Ranni" },
      { time: "17:20", operator: "KSRTC", type: "ksrtc", busClass: "FP", destination: "Vagamon", note: "Vagamon, Kattapana" },
      { time: "17:35", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Koothattukulam", note: "Round Trip Loop" },
      { time: "18:22", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Vagamon", note: "Vagamon" },
      { time: "18:40", operator: "Loop Bus", type: "private", busClass: "Ordinary", destination: "Unknown", note: "Round Trip Loop" },
      { time: "18:45", operator: "KSRTC", type: "ksrtc", busClass: "SF", destination: "Thrissur", note: "Thrissur, Kozhikode" },
      { time: "18:50", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ernakulam", note: "Ernakulam/Thrissur/Kozhikode" },
      { time: "19:20", operator: "KSRTC", type: "ksrtc", busClass: "LS", destination: "Ponkunnam", note: "Ponkunnam" }
    ],
  },
];
