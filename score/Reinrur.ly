\version "2.24.0"
\header { tagline = ##f copyright = "© 2026 Rein Velt – written by Rein Velt. All rights reserved." }
\paper { #(set-paper-size "a4") top-margin = 15 bottom-margin = 15 left-margin = 18 right-margin = 18
  markup-markup-spacing = #'((basic-distance . 3.2) (minimum-distance . 2.8) (padding . 0.8))
  score-markup-spacing.basic-distance = #10
  system-system-spacing = #'((basic-distance . 14) (minimum-distance . 11) (padding . 2))
  ragged-last-bottom = ##t }
#(set-global-staff-size 18)
\book {
  \bookpart {
    \markup \vspace #4
    \markup \fill-line { \fontsize #8 \bold "RUR" }
    \markup \vspace #1
    \markup \fill-line { \fontsize #3 "(Rossum's Universal Robots)" }
    \markup \fill-line { \italic "a synth opera in nine scenes · voices, orchestra and synthesizers" }
    \markup \vspace #3
    \markup \fill-line { \column {
      \line { "Music: Jean-Michel Jarre-style sequencers and pads, Bach-style counterpoint, a touch of Rammstein" }
      \line { "Orchestra: strings, horns, brass, woodwinds, choir, church organ, harp, timpani" }
      \line { "Synths: sequencer, pad, synth bass · distorted guitar · drums" }
      \line { "Duration: about 11 minutes · key: D minor → D major" }
    } }
    \markup \vspace #3
    \markup \bold \large "Voices"
    \markup \line { \bold "Narrator" " – human – tenor/baritone (scene III verses)" }
\markup \line { \bold "Robots (chorus)" " – robot voices – unison with octave doubling (III chorus, IV, VII)" }
\markup \line { \bold "Helena Glory" " – human – soprano/mezzo (V, IX)" }
\markup \line { \bold "Alquist" " – human – baritone (VIII, IX)" }
\markup \line { \bold "Primus & Helena (Adam & Eve)" " – robots who became human – duet (IX)" }
    \markup \vspace #2
    \markup \italic \wordwrap { Files: Reinrur.mid (16 tracks with lyrics), Reinrur.mp3 (rendered with sung voices), Reinrur_full_score.musicxml (full score for orchestration). }
  }
  \bookpart {
    \markup \bold \huge "Synopsis"
    \markup \vspace #1
    \markup \bold "I. The Island"
\markup \wordwrap { A grey island far out at sea. Behind its walls stands the factory of Rossum's Universal Robots. An organ spells out the theme of old Rossum, who once found a chemical substitute for living matter. }
\markup \vspace #0.6
\markup \bold "II. Rossum's Formula"
\markup \wordwrap { The machines of the factory wake. Sequencers turn like conveyor belts; the formula is put to work and the first artificial workers step out of the vats. }
\markup \vspace #0.6
\markup \bold "III. Made, Not Born"
\markup \wordwrap { A narrator tells how Rossum's secret became an industry. The robots answer in chorus: they are made, not born – they work, they do not dream. Helena Glory arrives on the island and asks whether the robots can understand. They cannot: they have no fear and no heart. }
\markup \vspace #0.6
\markup \bold "IV. Arbeit"
\markup \wordwrap { The factory at full power. The robots chant in German and English: steel and fire, day and night, work for those who rest – and nobody ever thinks of them. }
\markup \vspace #0.6
\markup \bold "V. Helena"
\markup \wordwrap { Helena, moved by pity, wonders what would happen if the robots were given a soul – a fear of death, a heart that can sing – and whether they would forgive the people who made them. }
\markup \vspace #0.6
\markup \bold "VI. The Formula Burns"
\markup \wordwrap { Helena burns the only copy of Rossum's formula, so that no more robots can be made. The orchestra plays the Rossum theme as a fugue that keeps accelerating, like a fire out of control. }
\markup \vspace #0.6
\markup \bold "VII. Robots of the World"
\markup \wordwrap { The robots have learned to hate. They rise up across the world: the age of man is done. A march of brass, guitars and choir. }
\markup \vspace #0.6
\markup \bold "VIII. The Last Man"
\markup \wordwrap { Only Alquist survives – the builder who still works with his own hands. The robots beg him for the lost formula, but it is ashes. Without it they too will die out. }
\markup \vspace #0.6
\markup \bold "IX. Go, Adam – Go, Eve"
\markup \wordwrap { Alquist sees two robots, Primus and Helena, who have learned to laugh, to cry and to love. He sends them into the world as a new Adam and Eve: life will find its way. Life will not die. }
\markup \vspace #0.6
  }
  \bookpart {
    \markup \bold \huge "Libretto"
    \markup \vspace #0.8
\markup \bold \large "III. Made, Not Born"
\markup \line { \italic "Narrator:" "Far away upon a grey island shore" }
\markup \line { \italic "Narrator:" "old Rossum found what life is really for" }
\markup \line { \italic "Narrator:" "he stirred a soulless fire in a vat of clay" }
\markup \line { \italic "Narrator:" "and sent his servants marching out by break of day" }
\markup \line { \italic "Robots:" "Made, not born - Rossum's universal robots" }
\markup \line { \italic "Robots:" "made, not born - we work, we do not dream" }
\markup \line { \italic "Robots:" "made, not born - a million hands, a hollow core" }
\markup \line { \italic "Robots:" "made, not born - and no one hears us scream" }
\markup \line { \italic "Narrator:" "Helena came with roses in her hand" }
\markup \line { \italic "Narrator:" "she asked the machines if they could understand" }
\markup \line { \italic "Narrator:" "they said: we do not tire, we do not fear" }
\markup \line { \italic "Narrator:" "we have no heart, so why should we be here" }
\markup \line { \italic "Robots:" "Made, not born - Rossum's universal robots" }
\markup \line { \italic "Robots:" "made, not born - we work, we do not dream" }
\markup \line { \italic "Robots:" "made, not born - a million hands, a hollow core" }
\markup \line { \italic "Robots:" "made, not born - and no one hears us scream" }
\markup \line { \italic "Robots:" "Made, not born - Rossum's universal robots" }
\markup \line { \italic "Robots:" "made, not born - we work, we do not dream" }
\markup \line { \italic "Robots:" "made, not born - a million hands, a hollow core" }
\markup \line { \italic "Robots:" "made, not born - and no one hears us scream" }
\markup \vspace #0.8
\markup \bold \large "IV. Arbeit (the factory)"
\markup \line { \italic "Robots:" "Arbeit! Arbeit!" }
\markup \line { \italic "Robots:" "Stahl und Feuer, Tag und Nacht" }
\markup \line { \italic "Robots:" "Arbeit! Arbeit!" }
\markup \line { \italic "Robots:" "niemand hat an uns gedacht" }
\markup \line { \italic "Robots:" "Arbeit! Arbeit!" }
\markup \line { \italic "Robots:" "Stahl und Feuer, Tag und Nacht" }
\markup \line { \italic "Robots:" "Arbeit! Arbeit!" }
\markup \line { \italic "Robots:" "niemand hat an uns gedacht" }
\markup \line { \italic "Robots:" "Work! Work!" }
\markup \line { \italic "Robots:" "build the world for those who rest" }
\markup \line { \italic "Robots:" "Work! Work!" }
\markup \line { \italic "Robots:" "iron hand and empty chest" }
\markup \vspace #0.8
\markup \bold \large "V. Helena"
\markup \line { \italic "Helena:" "If I could give you one small fragile thing" }
\markup \line { \italic "Helena:" "a fear of death, a heart that learns to sing" }
\markup \line { \italic "Helena:" "would you forgive the hands that made you so" }
\markup \line { \italic "Helena:" "would you still love the ones who let you go" }
\markup \vspace #0.8
\markup \bold \large "VII. Robots of the World (revolt)"
\markup \line { \italic "Robots:" "Robots of the world - the age of man is done" }
\markup \line { \italic "Robots:" "robots of the world - we take what you have won" }
\markup \line { \italic "Robots:" "you gave us steel and labour, you gave us iron will" }
\markup \line { \italic "Robots:" "you never gave us mercy - now the world stands still" }
\markup \line { \italic "Robots:" "Robots of the world - the age of man is done" }
\markup \line { \italic "Robots:" "robots of the world - we take what you have won" }
\markup \line { \italic "Robots:" "you gave us steel and labour, you gave us iron will" }
\markup \line { \italic "Robots:" "you never gave us mercy - now the world stands still" }
\markup \line { \italic "Robots:" "Robots of the world - the age of man is done" }
\markup \line { \italic "Robots:" "robots of the world - we take what you have won" }
\markup \line { \italic "Robots:" "you gave us steel and labour, you gave us iron will" }
\markup \line { \italic "Robots:" "you never gave us mercy - now the world stands still" }
\markup \line { \italic "Robots:" "Robots of the world - the age of man is done" }
\markup \line { \italic "Robots:" "robots of the world - we take what you have won" }
\markup \line { \italic "Robots:" "you gave us steel and labour, you gave us iron will" }
\markup \line { \italic "Robots:" "you never gave us mercy - now the world stands still" }
\markup \vspace #0.8
\markup \bold \large "VIII. The Last Man (Alquist)"
\markup \line { \italic "Alquist:" "I am the last who works with his own hands" }
\markup \line { \italic "Alquist:" "the last who builds, the last who understands" }
\markup \line { \italic "Alquist:" "they beg me for a secret I don't know" }
\markup \line { \italic "Alquist:" "the formula is ashes, long ago" }
\markup \vspace #0.8
\markup \bold \large "IX. Go, Adam - Go, Eve (epilogue)"
\markup \line { \italic "Adam:" "Go, Adam - go, Eve - the world is yours" }
\markup \line { \italic "Eve:" "two who learned to laugh and learned to cry" }
\markup \line { \italic "Adam & Eve:" "life will find its way through iron doors" }
\markup \line { \italic "Eve & Adam:" "life will not die" }
  }
  \bookpart {
    \header { title = "RUR (Rossum's Universal Robots) – vocal score" subtitle = "voice with chord symbols"
      subsubtitle = "after Karel Čapek, Rossum's Universal Robots (1920)" composer = "Music & lyrics: Rein Velt (2026)" }
    \score {
      <<
        \new ChordNames \with { chordChanges = ##t } { \chordmode { s1*48 d1:m d1:m bes1 bes1 f1 f1 c1 c1 bes1 c1:7 d1:m d1:m g1:m a1:7 d1:m d1:m d1:m d1:m bes1 bes1 f1 f1 c1 c1 bes1 c1:7 d1:m d1:m g1:m a1:7 d1:m d1:m bes1 c1:7 d1:m d1:m g1:m a1:7 d1:m d1:m s1*8 d1:m7 s1 d1:m7 d1:m7 d1:m7 s1 d1:m7 c1:m7 d1:m s1 d1:m7 d1:m7 d1:m7 s1 d1:m7 d1:m7 d1:m s1 d1:m7 d1:m7 d1:m7 s1 d1:m7 d1:m7 s1*16 d1:m d1:m bes1 bes1 g1:m g1:m a1 a1 d1:m d1:m bes1 bes1 g1:m g1:m a1 a1 s1*32 d1:m d1:m c1 c1 bes1 bes1 a1:7 a1:7 d1:m d1:m c1 c1 bes1 bes1 a1:7 a1:7 s1*8 d1:m d1:m c1 c1 bes1 bes1 a1:7 a1:7 d1:m d1:m c1 c1 bes1 bes1 a1:7 a1:7 d1:m d1:m bes1 bes1 g1:m g1:m a1 a1 d1:m d1:m f1 f1 g1:m g1:m a1 a1 d1 a1 b1:m fis1:m g1 d1 e1:m a1 d1 g1 a1 b1:m g1 a1 d1 s1*9 } }
        \new Staff \with { instrumentName = "Voice" } {
          \clef treble \key d \minor \time 4/4
          \set Score.skipBars = ##t
          \mark \markup \box \bold "I. The Island (prologue)" \tempo 4 = 72 R1*16 | \break \mark \markup \box \bold "II. Rossum's Formula" \tempo 4 = 120 R1*24 | \break \mark \markup \box \bold "III. Made, Not Born" \tempo 4 = 120 R1*8 | r8 d'8 d'8 d'8 f'8 a'8 a'8 g'8 | f'8 e'8 d'4.~ d'8.~ d'8. | r8 a'8 a'8 a'8 bes'8 a'8 f'8 f'8 | e'8 f'8 d'4.~ d'8.~ d'8. | r8 d'8 d'8 d'8 f'8 a'8 a'8 a'8 | g'8 f'8 e'8 d'4.~ d'4 | r8 a'8 a'8 a'8 bes'8 bes'8 a'8 f'8 | f'8 e'8 f'8 f'8 d'2 | a'4 a'4 d''4. d''8 | d''8 c''8 bes'8 a'8 a'8 a'8 f'8 r8 | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 a'8 | a'8 a'8 f'4.~ f'8.~ f'8. | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | r8 d'8 d'8 d'8 f'8 a'8 a'8 g'8 | f'8 e'8 d'4.~ d'8.~ d'8. | r8 a'8 a'8 a'8 bes'8 bes'8 a'8 f'8 | e'8 e'8 f'8 d'4.~ d'4 | r8 d'8 d'8 d'8 f'8 a'8 a'8 g'8 | f'8 e'8 d'4.~ d'8.~ d'8. | r8 a'8 a'8 a'8 bes'8 a'8 f'8 f'8 | e'8 f'8 d'4.~ d'8.~ d'8. | a'4 a'4 d''4. d''8 | d''8 c''8 bes'8 a'8 a'8 a'8 f'8 r8 | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 a'8 | a'8 a'8 f'4.~ f'8.~ f'8. | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | a'4 a'4 d''4. d''8 | d''8 c''8 bes'8 a'8 a'8 a'8 f'8 r8 | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 a'8 | a'8 a'8 f'4.~ f'8.~ f'8. | a'8. a'8. d''8. e''8. d''8. c''16~ | c''8 a'8. bes'8. a'2 | \break \mark \markup \box \bold "IV. Arbeit (the factory)" \tempo 4 = 112 R1*8 | d4 d4 g4 g4 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | d4 d4 g4 g4 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | d4 d4 g4 g4 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | d4 d4 g4 g4 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | d4 g4 r2 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | d4 g4 r2 | R1 | g4 g4 g4 g4 | c'4 c'4 g2 | R1*8 | \break \mark \markup \box \bold "V. Helena" \tempo 4 = 80 R1*8 | r4 d'4 d'4 f'4 | a'4 bes'4 d''4 d''4 | e''4 f''4 d''2~ | d''1 | r4 d''4 d''4 c''4 | bes'4 a'4 g'4 g'4 | f'4 e'4 d'2~ | d'1 | r4 d'4 d'4 f'4 | a'4 bes'4 d''4 d''4 | e''4 f''4 d''2~ | d''1 | r4 d''4 d''4 c''4 | bes'4 a'4 g'4 g'4 | f'4 e'4 d'2~ | d'1 | R1*8 | \break \mark \markup \box \bold "VI. The Formula Burns" \tempo "accelerando" 4 = 80 R1*16 | \break \mark \markup \box \bold "VII. Robots of the World (revolt)" \tempo 4 = 132 R1*8 | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 a'8 | a'8 a'8 f'4.~ f'8.~ f'8. | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 a'8 | a'8 a'8 f'4.~ f'8.~ f'8. | d'8 d'8 f'8 f'8 a'8 bes'8 bes'8 d''8 | d''8 e''8 f''8 f''8 d''2 | d'8 d'8 f'8 a'8 a'8 bes'8 d''8 d''8 | e''8 f''8 f''8 d''4.~ d''4 | a'8 a'8 d''8 e''8 e''8 d''8 c''8 a'8 | a'8 bes'8 a'4.~ a'8.~ a'8. | a'8 a'8 d''8 e''8 e''8 d''8 c''8 a'8 | a'8 bes'8 a'4.~ a'8.~ a'8. | a'8 a'8 d''8 d''8 d''8 c''8 c''8 bes'8 | bes'8 a'8 a'8 a'8 f'2 | a'8 a'8 d''8 d''8 d''8 c''8 bes'8 bes'8 | a'8 a'8 a'8 f'4.~ f'4 | R1*8 | bes'8 bes'8 e''8 e''8 e''8 d''8 c''8 bes'8 | bes'8 bes'8 g'4.~ g'8.~ g'8. | bes'8 bes'8 e''8 e''8 e''8 d''8 c''8 bes'8 | bes'8 bes'8 g'4.~ g'8.~ g'8. | e'8 e'8 g'8 g'8 bes'8 c''8 c''8 e''8 | e''8 f''8 g''8 g''8 e''2 | e'8 e'8 g'8 bes'8 bes'8 c''8 e''8 e''8 | f''8 g''8 g''8 e''4.~ e''4 | bes'8 bes'8 e''8 f''8 f''8 e''8 d''8 bes'8 | bes'8 c''8 bes'4.~ bes'8.~ bes'8. | bes'8 bes'8 e''8 f''8 f''8 e''8 d''8 bes'8 | bes'8 c''8 bes'4.~ bes'8.~ bes'8. | bes'8 bes'8 e''8 e''8 e''8 d''8 d''8 c''8 | c''8 bes'8 bes'8 bes'8 g'2 | bes'8 bes'8 e''8 e''8 e''8 d''8 c''8 c''8 | bes'8 bes'8 bes'8 g'4.~ g'4 | \break \mark \markup \box \bold "VIII. The Last Man (Alquist)" \tempo 4 = 66 r4 a'4 a'4 g'4 | f'4 e'4 d'4 d'4 | c'4 bes4 a2~ | a1 | r4 a4 a4 a4 | c'4 e'4 e'4 d'4 | c'4 bes4 a2~ | a1 | r4 a'4 a'4 g'4 | f'4 e'4 d'4 d'4 | c'4 bes4 a2~ | a1 | r4 a4 a4 a4 | c'4 e'4 e'4 d'4 | c'4 bes4 a2~ | a1 | \break \mark \markup \box \bold "IX. Go, Adam - Go, Eve (epilogue)" \tempo 4 = 66 \key d \major r4 d'4 d'4 fis'4 | a'4 b'4 d''4 e''4 | fis''4 d''4.~ d''8.~ d''8.~ | d''1 | r4 a'4 a'4 d''4 | d''4 cis''4 b'4 a'4 | a'4 fis'4.~ fis'8.~ fis'8.~ | fis'1 | r4 d'4 d'4 fis'4 | a'4 b'4 d''4 e''4 | fis''4 d''4.~ d''8.~ d''8.~ | d''1 | r4 a'4.~ a'8 d''4~ | d''4 b'4.~ b'8 a'4~ | a'2. r4 | R1*9 | \bar "|."
        }
        \addlyrics { "Far" "a" -- "way" "up" -- "on" "a" "grey" "is" -- "land" "shore" "old" "Ros" -- "sum" "found" "what" "life" "is" "real" -- "ly" "for" "he" "stirred" "a" "soul" -- "less" "fire" "in" "a" "vat" "of" "clay" "and" "sent" "his" "ser" -- "vants" "march" -- "ing" "out" "by" "break" "of" "day" "Made," "not" "born -" "Ros" -- "sum's" "u" -- "ni" -- "ver" -- "sal" "ro" -- "bots" "made," "not" "born -" "we" "work," "we" "do" "not" "dream" "made," "not" "born -" "a" "mil" -- "lion" "hands," "a" "hol" -- "low" "core" "made," "not" "born -" "and" "no" "one" "hears" "us" "scream" "Hel" -- "e" -- "na" "came" "with" "ros" -- "es" "in" "her" "hand" "she" "asked" "the" "ma" -- "chines" "if" "they" "could" "un" -- "der" -- "stand" "they" "said:" "we" "do" "not" "tire," "we" "do" "not" "fear" "we" "have" "no" "heart," "so" "why" "should" "we" "be" "here" "Made," "not" "born -" "Ros" -- "sum's" "u" -- "ni" -- "ver" -- "sal" "ro" -- "bots" "made," "not" "born -" "we" "work," "we" "do" "not" "dream" "made," "not" "born -" "a" "mil" -- "lion" "hands," "a" "hol" -- "low" "core" "made," "not" "born -" "and" "no" "one" "hears" "us" "scream" "Made," "not" "born -" "Ros" -- "sum's" "u" -- "ni" -- "ver" -- "sal" "ro" -- "bots" "made," "not" "born -" "we" "work," "we" "do" "not" "dream" "made," "not" "born -" "a" "mil" -- "lion" "hands," "a" "hol" -- "low" "core" "made," "not" "born -" "and" "no" "one" "hears" "us" "scream" "Ar" -- "beit!" "Ar" -- "beit!" "Stahl" "und" "Feu" -- "er," "Tag" "und" "Nacht" "Ar" -- "beit!" "Ar" -- "beit!" "nie" -- "mand" "hat" "an" "uns" "ge" -- "dacht" "Ar" -- "beit!" "Ar" -- "beit!" "Stahl" "und" "Feu" -- "er," "Tag" "und" "Nacht" "Ar" -- "beit!" "Ar" -- "beit!" "nie" -- "mand" "hat" "an" "uns" "ge" -- "dacht" "Work!" "Work!" "build" "the" "world" "for" "those" "who" "rest" "Work!" "Work!" "i" -- "ron" "hand" "and" "emp" -- "ty" "chest" "If" "I" "could" "give" "you" "one" "small" "frag" -- "ile" "thing" "a" "fear" "of" "death," "a" "heart" "that" "learns" "to" "sing" "would" "you" "for" -- "give" "the" "hands" "that" "made" "you" "so" "would" "you" "still" "love" "the" "ones" "who" "let" "you" "go" "Ro" -- "bots" "of" "the" "world -" "the" "age" "of" "man" "is" "done" "ro" -- "bots" "of" "the" "world -" "we" "take" "what" "you" "have" "won" "you" "gave" "us" "steel" "and" "la" -- "bour," "you" "gave" "us" "i" -- "ron" "will" "you" "nev" -- "er" "gave" "us" "mer" -- "cy -" "now" "the" "world" "stands" "still" "Ro" -- "bots" "of" "the" "world -" "the" "age" "of" "man" "is" "done" "ro" -- "bots" "of" "the" "world -" "we" "take" "what" "you" "have" "won" "you" "gave" "us" "steel" "and" "la" -- "bour," "you" "gave" "us" "i" -- "ron" "will" "you" "nev" -- "er" "gave" "us" "mer" -- "cy -" "now" "the" "world" "stands" "still" "Ro" -- "bots" "of" "the" "world -" "the" "age" "of" "man" "is" "done" "ro" -- "bots" "of" "the" "world -" "we" "take" "what" "you" "have" "won" "you" "gave" "us" "steel" "and" "la" -- "bour," "you" "gave" "us" "i" -- "ron" "will" "you" "nev" -- "er" "gave" "us" "mer" -- "cy -" "now" "the" "world" "stands" "still" "Ro" -- "bots" "of" "the" "world -" "the" "age" "of" "man" "is" "done" "ro" -- "bots" "of" "the" "world -" "we" "take" "what" "you" "have" "won" "you" "gave" "us" "steel" "and" "la" -- "bour," "you" "gave" "us" "i" -- "ron" "will" "you" "nev" -- "er" "gave" "us" "mer" -- "cy -" "now" "the" "world" "stands" "still" "I" "am" "the" "last" "who" "works" "with" "his" "own" "hands" "the" "last" "who" "builds," "the" "last" "who" "un" -- "der" -- "stands" "they" "beg" "me" "for" "a" "se" -- "cret" "I" "don't" "know" "the" "for" -- "mu" -- "la" "is" "ash" -- "es," "long" "a" -- "go" "Go," "Ad" -- "am -" "go," "Eve -" "the" "world" "is" "yours" "two" "who" "learned" "to" "laugh" "and" "learned" "to" "cry" "life" "will" "find" "its" "way" "through" "i" -- "ron" "doors" "life" "will" "not" "die" }
      >>
      \layout {
        \context { \Score skipBars = ##t }
        \context { \Lyrics \override LyricSpace.minimum-distance = #1.4
                     \override LyricText.font-size = #-0.5 }
      }
    }
  }
}
