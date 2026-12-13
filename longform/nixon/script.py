"""The Night Nixon Ended the Gold Standard (August 15, 1971). FinanceHubW long-form, US series
"Money History, Real Footage". Every claim is sourced: see SOURCES at the bottom and the on-screen source tags.

Built by longform/edit.py. Each scene is (visual, narration). Real archival soundbites (BITES) play the speaker's own
voice and picture, cut to the second from the transcript of the source; CLIPS put an exact moment of a named
archival film behind the narration. AV lists those films and their licences.
"""

TITLE = "The Night Nixon Ended the Gold Standard"
YT_TITLE = "The Night Nixon Ended the Gold Standard (August 15, 1971)"
NARRATOR = "am_michael"          # an American narrator for an American story (Kokoro voice, cloned by Chatterbox)
DOC_HEADER = "RECORD  ·  THE GOLD WINDOW, 1944-1971"
MAP_HOT = {"United States of America", "United Kingdom", "France", "Germany", "Switzerland"}
SOUND2 = True

AV = {
    "nixon": {"archive": "1971-president-nixon-address-to-the-nation-outlining-a-new-economic-policy-the-challenge-of-peace",
              "file": "1971 President Nixon Address to the Nation Outlining a New Economic Policy  The Challenge of Peace.mp4",
              "fit": True, "color": True,
              "credit": "Nixon address, Aug 15 1971 (US government work, public domain), Internet Archive"},
    "reagan": {"commons": "President Reagan's Address to the Nation on the Economy, February 5, 1981.webm",
               "fit": True, "color": True,
               "credit": "Reagan address, Feb 5 1981: Ronald Reagan Presidential Library (CC BY 3.0), Wikimedia Commons"},
    "dollar53": {"archive": "Understandin_2",
                 "credit": "Understanding the Dollar (1953), Prelinger Archives (public domain)"},
    "energy75": {"archive": "WhentheC1975",
                 "credit": "When the Circuit Breaks (1975), Prelinger Archives (public domain)"},
    "gold33": {"archive": "1933-11-06_City_Gold_Rush_Starts",
               "credit": "City Gold Rush Starts (1933), Universal Newsreel (public domain)"},
}

NIXON = "PRESIDENT NIXON  ·  OVAL OFFICE  ·  AUGUST 15, 1971"

# Each beat: visual, narration, and what sits behind it.
#   bite=(av, start, end)        the speaker's own words (narration text = exactly what is said, for captions)
#   clip=(av, start)             an exact moment of an archival film behind the narration
#   photo="Commons search"       a public-domain / free-licence photo
#   broll="query"                stock or archive search (Pexels, Pixabay, Commons; "archive:" = Internet Archive)
#   doc="STAMP"                  the card becomes a paper record with a rubber stamp
#   map=(origin, [dests])        animated map
#   src="..."                    the on-screen source tag
#   sfrom=x                      a counting number starts from this sourced figure
B = [
    # ------------------------------------------------------------------ cold open (real voice first, ~35 s to title)
    dict(v=f"bite|{NIXON}",
         n="I have directed Secretary Connally to suspend temporarily the convertibility of the dollar into gold.",
         bite=("nixon", 582.85, 588.8)),
    dict(v="card|Sunday night, August 15, 1971|Carried on every network",
         n="Sunday night, August 15th, 1971. Americans sat down to watch Bonanza. They got the President instead. "
           "And with that one sentence, he broke a promise the whole world's money had been built on.",
         clip=("nixon", 22.0), src="Source: Nixon Library, Aug 15 1971 · PBS Commanding Heights"),
    dict(v="stat|$35|one ounce of gold|the price the dollar was tied to",
         n="For more than twenty five years, the deal was simple. A foreign government could hand the United States "
           "thirty five dollars, and get back one ounce of gold.",
         photo="Gold Vault, U. S. Depository, Fort Knox, Ky", src="Source: Federal Reserve History · US State Department"),
    dict(v="stat|11%|US inflation in 1974|three years after the speech",
         n="After that night, nobody could. Within three years, American prices were rising eleven percent a year.",
         broll="archive:inflation prices", sfrom=0.0, src="Source: US Bureau of Labor Statistics, CPI annual average 1974"),
    dict(v="stat|$3,833|the same ounce of gold, December 9, 2026|about 110 times the old price",
         n="Today, that same ounce costs about three thousand eight hundred dollars, after a record close of almost five "
           "thousand five hundred dollars in January. So did Nixon save the dollar? Or break it? To answer that, we have to "
           "go back to a secret weekend in the mountains, and a promise made in 1944.",
         broll="gold bars", sfrom=35.0, src="Source: gold closes, 9 Dec and 29 Jan 2026 (MeltValue)"),
    dict(v="title|The Night Nixon Ended the Gold Standard|August 15, 1971", n="The night Nixon ended the gold standard.",
         clip=("nixon", 8.0)),

    # ------------------------------------------------------------------ chapter 1
    dict(v="title|Chapter 1|The Promise", n="Chapter one. The promise.", photo="Morgenthau Bretton Woods opening 1944"),
    dict(v="card|July 1944|Bretton Woods, New Hampshire|44 countries",
         n="July 1944. The Second World War is still being fought. In a hotel in the mountains of New Hampshire, delegates "
           "from forty four countries meet to design the money of the world that will come after it.",
         photo="Morgenthau Bretton Woods opening 1944", src="Source: Federal Reserve History"),
    dict(v="card|What else came out of Bretton Woods|The International Monetary Fund · The World Bank",
         n="The same conference created the International Monetary Fund and the World Bank. Both still exist. But the "
           "heart of the deal was a promise about the dollar. It took until 1958 for the whole system to be fully up and "
           "running.",
         photo="Bretton Woods Conference room", src="Source: Federal Reserve History"),
    dict(v="card|The deal|Every currency tied to the dollar. The dollar tied to gold at $35 an ounce.",
         n="The deal had two parts. Every other currency would be tied to the dollar. And the dollar would be tied to gold, "
           "at thirty five dollars an ounce. Foreign governments could swap their dollars for American gold. The dollar "
           "wasn't just as good as gold. On paper, it was a claim on it.",
         broll="gold bullion bars vault", src="Source: Federal Reserve History"),
    dict(v="stat|3/4|of the world's official gold reserves|held by the United States",
         n="Why would the world agree? Because America held about three quarters of all the official gold reserves on "
           "earth. Much of it sat in vaults like this one, at Fort Knox, Kentucky.",
         photo="U. S. Gold Depository, Ft. Knox, KY (69807)", src="Source: Federal Reserve History"),
    dict(v="card|One catch|Since 1933, Americans could not legally hold gold bullion",
         n="There was one catch. Ordinary Americans were left out. Since 1933, holding gold bullion had been against the "
           "law in the United States. Only foreign governments could cash in. Remember that. It comes back.",
         clip=("gold33", 4.0), broll="archive:gold 1933", src="Source: Executive Order 6102 (1933) · Ford Library, Dec 31 1974"),

    # ------------------------------------------------------------------ chapter 2
    dict(v="title|Chapter 2|Too Many Dollars", n="Chapter two. Too many dollars.", broll="us dollar bills money"),
    dict(v="card|The 1950s and 60s|Dollars pile up abroad",
         n="Through the 1950s and 60s, dollars flowed out of America. Foreign aid to rebuild Europe and Japan. Military "
           "spending around the world, and then the war in Vietnam. American companies investing overseas. Every year, "
           "more dollars piled up in foreign central banks. And every one of them was a claim on the same pile of gold. Nixon "
           "himself put a number on the aid.",
         clip=("dollar53", 40.0), broll="archive:dollar", src="Source: US State Department, Office of the Historian"),
    dict(v=f"bite|{NIXON}",
         n="At the end of World War II, the economies of the major industrial nations of Europe and Asia were shattered. To help them get on their feet and to protect their freedom, the United States has provided over the past 25 years 143 billion dollars in foreign aid. That was the right thing for us to do.",
         bite=("nixon", 766.9, 791.35)),
    dict(v="card|The Triffin dilemma|The world needed more dollars. More dollars meant less gold behind each one.",
         n="An economist named Robert Triffin saw the trap. The world needed more and more dollars to trade with. But the "
           "more dollars America sent out, the less gold stood behind each one. Keep supplying dollars, and one day "
           "confidence cracks. Stop supplying them, and world trade chokes. Economists still call it the Triffin dilemma.",
         broll="us dollar bills printing", src="Source: Wikipedia, Triffin dilemma"),
    dict(v="card|“Exorbitant privilege”|Valéry Giscard d'Estaing, French finance minister, 1960s",
         n="Not everyone thought the system was fair. America could pay for things abroad in its own currency, and other "
           "countries had to hold those dollars as savings. In the 1960s, France's finance minister, Valéry Giscard "
           "d'Estaing, gave it a name that stuck. An exorbitant privilege.",
         broll="archive:paris 1960s", src="Source: Wikipedia, Exorbitant privilege"),
    dict(v="stat|$14 billion vs $13.2 billion|1966: dollars held by foreign central banks vs. all US gold",
         n="By 1966, central banks outside the United States held fourteen billion dollars. America's entire gold stock was "
           "worth thirteen point two billion. If everyone asked for gold at once, the promise could not be kept.",
         photo="U. S. Gold Depository, Ft. Knox, KY (69810)", src="Source: Wikipedia, Nixon shock (citing Mundell)"),
    dict(v="timeline|1960|Panic buying pushes gold to $40 in London|1961|Eight central banks form the London Gold Pool|1965|De Gaulle says France wants gold|1968|The Gold Pool collapses",
         n="The cracks showed early. In October 1960, panic buying pushed gold in London to forty dollars an ounce. Eight "
           "central banks teamed up to hold it at thirty five. In 1965, President Charles de Gaulle said France would turn "
           "its dollars into gold. And in March 1968, the gold pool collapsed.",
         broll="gold coins", src="Source: Federal Reserve History · Wikipedia, Nixon shock"),
    dict(v="card|Defending the dollar|1961: the Treasury steps into currency markets|1962: Fed currency swaps with 9 central banks",
         n="Washington fought to hold the line. In 1961, the Treasury started buying and selling currencies to defend the "
           "dollar, for the first time since the war. The next year, the Federal Reserve set up emergency currency swaps "
           "with nine other central banks. And after the gold pool collapsed, gold had two prices: an official thirty five "
           "dollars, used only between governments, and a market price for everyone else.",
         broll="federal reserve building", src="Source: Federal Reserve History"),
    dict(v="stat|5.4%|inflation at the end of the 1969-70 recession|unemployment: 6%",
         n="At home, prices were climbing too. By the end of the 1969 to 1970 recession, unemployment was six percent, and "
           "inflation was five point four percent. Both at the same time. Nixon would describe what that felt like on national "
           "television.",
         clip=("energy75", 478.0), broll="archive:prices", sfrom=0.0, src="Source: Federal Reserve History"),
    dict(v=f"bite|{NIXON}",
         n="One of the cruelest legacies of the artificial prosperity produced by war is inflation. Inflation robs every American, every one of you.",
         bite=("nixon", 361.9, 370.95)),
    dict(v=f"bite|{NIXON}",
         n="For example, in the four war years between 1965 and 1969, your wage increases were completely eaten up by price increases. Your paychecks were higher, but you were no better off.",
         bite=("nixon", 385.05, 401.05)),

    # ------------------------------------------------------------------ chapter 3
    dict(v="title|Chapter 3|Summer 1971", n="Chapter three. Summer, 1971.", photo="U. S. Gold Depository, Ft. Knox, KY (69810)"),
    dict(v="card|May to August 1971|Europe stops defending the dollar",
         n="In May 1971, West Germany stopped defending the dollar and let its own currency float. Over the next three "
           "months, the dollar fell seven and a half percent against the German mark. On August 5th, a report from "
           "Congress said the dollar should be devalued. On August 9th, Switzerland left the system too.",
         map=("Washington", ["London", "Bonn", "Bern"]), src="Source: Wikipedia, Nixon shock"),
    dict(v="stat|$3 billion|Britain's request, around August 11, 1971|reportedly to protect its dollar reserves with gold; accounts differ",
         n="Then, around August 11th, Britain reportedly asked the Treasury to protect about three billion dollars of its "
           "reserves with gold. Accounts still differ on exactly what it asked for. But one of America's closest allies "
           "wanted gold. Who would be next? Four days later, Nixon would tell the country who he blamed.",
         photo="Gold Vault, U. S. Depository, Fort Knox, Ky#1", sfrom=3.0,
         src="Source: PBS Commanding Heights · Wikipedia, Nixon shock"),
    dict(v=f"bite|{NIXON}",
         n="In the past seven years, there's been an average of one international monetary crisis every year. Now, who gains "
           "from these crises? Not the working man, not the investor, not the real producers of wealth. The gainers are the "
           "international money speculators. Because they thrive on crises, they help to create them. In recent weeks, the "
           "speculators have been waging an all-out war on the American dollar.",
         bite=("nixon", 535.95, 563.55)),
    dict(v="card|Less than half|The US gold stock in August 1971, vs. its postwar peak",
         n="By August 1971, America's gold stock had fallen to less than half of its postwar peak. And there were far more "
           "dollars abroad than gold to cover them. Something had to give.",
         broll="empty bank vault", src="Source: Wikipedia, Nixon shock · Federal Reserve History"),

    # ------------------------------------------------------------------ chapter 4
    dict(v="title|Chapter 4|Three Days at Camp David", n="Chapter four. Three days at Camp David.",
         photo="Exterior of Camp David lodge with swimming pool"),
    dict(v="card|Friday, August 13, 1971|Camp David, Maryland|Nixon and 15 advisers",
         n="Friday, August 13th, 1971. Nixon gathers fifteen advisers at Camp David, the presidential retreat in the "
           "Maryland hills. The meeting is kept secret.",
         photo="Richard M. Nixon standing in front of a window inside the Camp David lodge", src="Source: Federal Reserve History · Nixon Library"),
    dict(v="card|In the room|Treasury Secretary John Connally · Fed Chairman Arthur Burns · Treasury official Paul Volcker",
         n="In the room: John Connally, the Treasury Secretary. Arthur Burns, the chairman of the Federal Reserve. And a "
           "Treasury official named Paul Volcker, who eight years later would run the Fed himself. Budget director George "
           "Shultz was there too.",
         photo="Portrait of John Connally, Secretary of the Treasury - NARA - 194732", src="Source: Federal Reserve History · Nixon Library photo records"),
    dict(v="card|Fed Chairman Arthur Burns|“Pravda would write that this was a sign of the collapse of capitalism.”|Camp David, August 1971, as recounted by PBS Commanding Heights",
         n="Burns argued against the plan. He warned that the Soviet newspaper Pravda would call it a sign "
           "that capitalism was collapsing. He was overruled.",
         doc="", photo="Arthur Burns Talking outside of the Cabinet Room"),
    dict(v="card|The plan|Close the gold window · Freeze wages and prices for 90 days · A 10% tax on imports",
         n="By Sunday they had a plan in three parts. Close the gold window, so foreign governments could no longer swap "
           "dollars for gold. Freeze every wage and price in America for ninety days, the first controls like that "
           "outside wartime. And put a ten percent surcharge on imports.",
         src="Source: Federal Reserve History"),
    dict(v="card|Timing|Announce Sunday night, before markets open Monday",
         n="It had to be announced before the markets opened on Monday morning. That meant Sunday night, in prime time. "
           "That meant interrupting Bonanza.",
         clip=("nixon", 3.0), src="Source: PBS Commanding Heights"),

    # ------------------------------------------------------------------ chapter 5
    dict(v="title|Chapter 5|Sunday Night", n="Chapter five. Sunday night.", clip=("nixon", 40.0)),
    dict(v=f"bite|{NIXON}", n="The time has come for a new economic policy for the United States.",
         bite=("nixon", 80.65, 84.95)),
    dict(v="card|Jobs first|A 10% tax credit for new equipment · Repeal of the 7% tax on cars",
         n="He started with jobs. A tax credit for businesses that bought new equipment, and an end to the seven percent "
           "tax on new cars. Then he turned to prices.",
         clip=("nixon", 160.0), src="Source: Nixon's address, Aug 15 1971 (American Presidency Project)"),
    dict(v=f"bite|{NIXON}", n="I am today ordering a freeze on all prices and wages throughout the United States for a period of 90 days.",
         bite=("nixon", 432.45, 440.45)),
    dict(v="card|“First, it is temporary”|The freeze: 90 days",
         n="He promised the freeze would not last.",
         clip=("nixon", 455.0), src="Source: Nixon's address, Aug 15 1971"),
    dict(v=f"bite|{NIXON}", n="First, it is temporary.", bite=("nixon", 469.95, 471.65)),
    dict(v="card|Executive Order 11615|A 90-day freeze on wages and prices",
         n="Every wage and every price in the country, frozen by executive order. Then he turned to the dollar. Listen for "
           "one word.",
         doc="FROZEN", src="Source: Executive Order 11615 · Wikipedia, Nixon shock"),
    dict(v=f"bite|{NIXON}",
         n="I have directed Secretary Connally to suspend temporarily the convertibility of the dollar into gold or other "
           "reserve assets, except in amounts and conditions determined to be in the interest of monetary stability and in "
           "the best interest of the United States.",
         bite=("nixon", 582.85, 598.15)),
    dict(v="card|“Temporarily”|The gold window closes",
         n="Temporarily. Then he spoke straight to the people watching about their own money.",
         clip=("nixon", 600.0), doc="CLOSED", src="Source: Nixon's address, Aug 15 1971"),
    dict(v=f"bite|{NIXON}",
         n="If you want to buy a foreign car or take a trip abroad, market conditions may cause your dollar to buy slightly "
           "less. But if you are among the overwhelming majority of Americans who buy American-made products in America, "
           "your dollar will be worth just as much tomorrow as it is today.",
         bite=("nixon", 615.1, 636.75)),
    dict(v="card|“Just as much tomorrow”|True for 90 days of frozen prices",
         n="With prices frozen, that was true, for a while. The freeze would not last forever. Then he finished with a warning "
           "to the rest of the world.",
         broll="archive:supermarket 1970s", src="Source: Federal Reserve History"),
    dict(v=f"bite|{NIXON}",
         n="I am determined that the American dollar must never again be a hostage in the hands of international speculators.",
         bite=("nixon", 690.95, 698.95)),
    dict(v=f"bite|{NIXON}",
         n="As a temporary measure, I am today imposing an additional tax of 10 percent on goods imported into the United States.",
         bite=("nixon", 709.1, 719.85)),
    dict(v="card|That night|The phone calls",
         n="That night, the White House phone log shows Nixon calling House Republican leader Gerald Ford at 9:39, and then "
           "Treasury Secretary Connally. The plan was out. Now the world had to react.",
         clip=("nixon", 1060.0), src="Source: Nixon Library, daily almanac, Aug 15 1971"),
    dict(v="stat|+32.93|points on the Dow, Monday, August 16, 1971|a record one-day gain at the time",
         n="Monday morning, Wall Street loved it. The Dow Jones jumped almost thirty three points, the biggest one-day gain "
           "it had ever recorded. The New York Times praised the President's boldness. Fifteen months later, Nixon won "
           "re-election in a landslide.",
         broll="archive:stock exchange", sfrom=0.0, src="Source: New York Fed Monthly Review, Sept 1971 · Wikipedia"),

    # ------------------------------------------------------------------ chapter 6
    dict(v="title|Chapter 6|Temporary", n="Chapter six. Temporary.", broll="gold bars"),
    dict(v="card|December 1971|The Smithsonian Agreement|Gold: $35 to $38 an ounce",
         n="In December, the ten leading industrial nations met at the Smithsonian Institution in Washington. The dollar "
           "was devalued. Gold went from thirty five dollars an ounce to thirty eight, and the import tax was dropped. Nixon called it the most significant "
           "monetary agreement in the history of the world.",
         doc="DEVALUED", src="Source: US State Department, Office of the Historian · Chatham House"),
    dict(v="card|“Our currency, but your problem”|Treasury Secretary John Connally",
         n="His Treasury Secretary, John Connally, is remembered for telling the other big economies that the dollar is "
           "our currency, but it's your problem.",
         photo="Portrait of John Connally, Secretary of the Treasury - NARA - 194732", src="Source: Chatham House, Sept 2021"),
    dict(v="timeline|Feb 1973|The dollar is devalued again|Mar 1973|Major currencies float|Jun 1973|Price controls return|Apr 1974|Most controls end",
         n="It didn't hold. Fourteen months later, in February 1973, the dollar was devalued again. In March, the major currencies began "
           "to float against each other. The fixed system built at Bretton Woods was over. And the freeze? Inflation almost "
           "stopped for ninety days, then came back. Controls returned in June 1973, and mostly ended in April 1974.",
         broll="archive:inflation", src="Source: US State Department · Federal Reserve History · PBS"),
    dict(v="card|Summer 1973|The second freeze|About a million baby chicks killed, TIME reported",
         n="The second freeze showed the cost of fixing prices by law. With feed getting dearer and chicken prices capped, "
           "TIME magazine reported in July 1973 that poultry farmers were gassing and drowning about a million baby chicks, "
           "rather than raise them at a loss.",
         broll="baby chicks farm", src="Source: TIME, 'Controls: A Threat of Food Shortage', Jul 9 1973"),
    dict(v="card|The Burns tapes|Nixon pressed the Fed for easier money before the 1972 election",
         n="There's another piece of the story. The White House tapes show Nixon pressing Arthur Burns, directly and "
           "through George Shultz, for easier money before the 1972 election. If I have to talk to him again, I'll do it, "
           "he told Shultz in December 1971. The Fed did loosen. Whether that was the pressure or Burns's own judgment, "
           "economists still debate.",
         photo="Arthur Burns Talking outside of the Cabinet Room", src="Source: Burton Abrams, Journal of Economic Perspectives, 2006"),
    dict(v="chart|US inflation, 1971 to 1981 (%)|1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981|4.4,3.2,6.2,11.0,9.1,5.8,6.5,7.6,11.3,13.5,10.3|%|Consumer prices, annual average change. Source: US Bureau of Labor Statistics",
         n="What followed is what economists call the Great Inflation. Prices rose eleven percent in 1974, and thirteen and "
           "a half percent in 1980. Oil shocks in 1973 and 1979 made it worse, and economists still argue over how much "
           "of it came from 1971. But the anchor was gone.",
         clip=("energy75", 455.0), broll="archive:energy crisis"),
    dict(v="bite|WHEN THE CIRCUIT BREAKS (1975 FILM)",
         n="Then in 1973, the big Middle East producers cut off oil shipments to major consuming countries. When the embargo was lifted, the price of foreign oil had jumped from three to twelve dollars a barrel, four times higher than before.",
         bite=("energy75", 450.95, 466.2)),
    dict(v="bite|A CONSUMER, 1975  ·  WHEN THE CIRCUIT BREAKS",
         n="Well, just looking at my bills, I'm getting upset, paying more for electricity every month, and the gasoline is going up.",
         bite=("energy75", 473.9, 483.35)),
    dict(v="stat|-45%|the Dow, January 1973 to December 1974|bottom: 577.60 on December 6, 1974",
         n="And Wall Street's cheer from 1971 was long gone. From January 1973 to December 1974, the Dow lost more than "
           "forty five percent of its value.",
         broll="archive:stock exchange", sfrom=0.0, src="Source: Wikipedia, 1973-74 stock market crash"),
    dict(v="card|December 31, 1974|Americans may own gold again",
         n="Remember the catch? On the last day of 1974, the ban ended, and President Ford signed an order revoking the "
           "old gold rules. For the first time since 1933, Americans could own gold. And its price was set by the market.",
         doc="REVOKED", src="Source: Ford Library, White House press release, Dec 31 1974"),
    dict(v="stat|$835|an ounce of gold in London, January 18, 1980|almost 24 times the old promise",
         n="By January 1980, an ounce of gold sold in London for eight hundred and thirty five dollars. Almost twenty four "
           "times the old promise.",
         photo="Line at a gas station, June 15, 1979", sfrom=35.0, src="Source: Federal Reserve Bank of Cleveland, Jan 28 1980"),
    dict(v="card|February 1981|A new President, a 1960 dollar",
         n="A year later, a new President went on television to show Americans what had happened to their money.",
         clip=("reagan", 140.0), src="Source: Reagan Library"),
    dict(v="bite|PRESIDENT REAGAN  ·  ADDRESS ON THE ECONOMY  ·  FEBRUARY 5, 1981",
         n="Here is a dollar such as you earned, spent, or saved in 1960, and here is a quarter, a dime, and a penny. "
           "Thirty-six cents. That's what this 1960 dollar is worth today.",
         bite=("reagan", 155.1, 172.35)),
    dict(v="card|Paul Volcker|From Camp David to the Federal Reserve",
         n="The man who would finally break that inflation was the Treasury official from Camp David, Paul Volcker. "
           "That story is coming in our next film.",
         broll="federal reserve building washington", src="Source: Federal Reserve History"),

    # ------------------------------------------------------------------ chapter 7
    dict(v="title|Chapter 7|What It Means for Your Money", n="Chapter seven. What it means for your money.",
         clip=("dollar53", 245.0), broll="archive:dollar"),
    dict(v="card|Fiat money|Valuable because people trust it, not because it can be swapped for metal",
         n="Since that night, the dollar has been what economists call fiat money. It is worth something because people "
           "trust it and the law says so, not because you can swap it for metal. So its value comes down to one thing: "
           "what it can buy.",
         broll="us dollar bills", src="Source: Federal Reserve History"),
    dict(v="bite|UNDERSTANDING THE DOLLAR (1953 FILM)",
         n="Now let's say that one dollar will buy five cans of soup. We can think of the value of a dollar as five cans of soup. Another day, if a dollar will buy only four cans, its value has gone down.",
         bite=("dollar53", 245.25, 261.4)),
    dict(v="stat|$8.24|buys what $1 bought in August 1971|consumer prices, Aug 1971 to Nov 2026",
         n="So take one dollar from August 1971. To buy the same things today, you would need about eight dollars and twenty "
           "four cents. Put the other way, today's dollar buys about what twelve cents bought then.",
         clip=("dollar53", 250.0), broll="archive:dollar", sfrom=1.0, src="Source: BLS consumer price index, Aug 1971 (40.8) and Nov 2026 (336.04)"),
    dict(v="stat|3.7%|consumer prices, November 2026 vs. a year earlier",
         n="And it hasn't stopped. In November 2026, consumer prices were three point seven percent higher than a year "
           "earlier.",
         broll="supermarket prices shopping", sfrom=0.0, src="Source: BLS, CPI release, Dec 10 2026"),
    dict(v="stat|$40 trillion|US federal debt, passed in August 2026|$412 billion in 1971",
         n="Since 1971, no metal in a vault has limited how many dollars can exist. In 1971, the federal debt was about "
           "four hundred and twelve billion dollars. In August 2026, it passed forty trillion. Close to a hundred times "
           "bigger.",
         broll="us capitol building", sfrom=40.0, src="Source: FRED (US Treasury), Q3 1971 · AP via OPB, Aug 2026"),
    dict(v="stat|56.7%|of the world's central bank reserves are in dollars|IMF, second quarter of 2026",
         n="And yet, the dollar is still the world's money. About fifty seven percent of the reserves that central banks "
           "hold are in dollars, according to the IMF. The gold left. The trust stayed.",
         broll="world map currency", sfrom=56.7, src="Source: IMF, COFER data, Sept 30 2026"),
    dict(v="card|Was it a mistake?|Supporters: the old system was already breaking|Critics: it removed the last brake on inflation",
         n="So was Nixon wrong? Supporters of the decision say the old system was already breaking, and that floating "
           "currencies let the dollar absorb shocks that would have shattered a fixed rate. Critics say it removed the "
           "last brake on inflation and on government borrowing. On one point, both sides agree. There was no going back.",
         clip=("nixon", 900.0), src="Arguments summarised from Federal Reserve History and Chatham House"),
    dict(v="card|The lesson|A dollar left in a drawer since 1971 lost almost 9/10 of its buying power",
         n="The practical lesson is the one Reagan held up in his hand. Money that sits still loses value. A dollar left in "
           "a drawer since 1971 has lost almost nine tenths of its buying power. So savings, wages and prices have to be "
           "measured against inflation, not against the number printed on the bill. This isn't financial advice. It's "
           "arithmetic.",
         clip=("dollar53", 355.0), broll="archive:dollar", src="Source: BLS consumer price index"),
    dict(v="card|“Temporary”|Nixon's last words that night",
         n="That Sunday night, Nixon promised the suspension was temporary. He ended the speech like this.",
         clip=("nixon", 1000.0)),
    dict(v=f"bite|{NIXON}", n="I say, let Americans reply: Our best days lie ahead.", bite=("nixon", 1038.95, 1046.1)),
    dict(v="card|Fifty-five years later|The gold window has never reopened",
         n="The gold window was closed temporarily, on August 15th, 1971. Fifty five years later, it has never reopened. "
           "Every source for this film is in the description. If we got something wrong, tell us in the comments and we'll "
           "correct it. Next time: the man who broke the Great Inflation.",
         clip=("nixon", 1087.0), src="Sources in the description"),
]

SCENES = [(b["v"], b["n"]) for b in B]
BROLL = [b.get("broll", "archive:1971" if ("bite" in b or "clip" in b) else "gold bars") for b in B]
BITES = {i: (b["bite"][0], b["bite"][1], b["bite"][2], b["n"]) for i, b in enumerate(B) if "bite" in b}
CLIPS = {i: b["clip"] for i, b in enumerate(B) if "clip" in b and "bite" not in b}
PHOTOS = {i: b["photo"] for i, b in enumerate(B) if "photo" in b and "clip" not in b}
DOCS = {i: b["doc"] for i, b in enumerate(B) if "doc" in b}
MAPS = {i: b["map"] for i, b in enumerate(B) if "map" in b}
LABELS = {i: b["src"] for i, b in enumerate(B) if "src" in b and "doc" not in b}
STAT_FROM = {i: b["sfrom"] for i, b in enumerate(B) if "sfrom" in b}
NEWS = {}
PLACES = {"Washington": (-77.04, 38.90), "London": (-0.13, 51.51), "Paris": (2.35, 48.86), "Bonn": (7.10, 50.73),
          "Bern": (7.45, 46.95)}
HOLD = {len(SCENES) - 1: 22.0}          # the 20 s end screen YouTube needs for end-screen elements

THUMB = {"frame": ("nixon", 588.0), "frame_right": True,
         "lines": [("AUG 15, 1971", 132, "gold"), ("DOLLAR CUT", 96, "white"), ("FROM GOLD", 96, "box")],
         "stamp": "CLOSED", "stamp_x": 700, "stamp_y": 430}

DESC_INTRO = ("On Sunday night, August 15, 1971, President Nixon went on television and cut the last link between the "
              "US dollar and gold. This is the story of the promise made at Bretton Woods in 1944, the run on America's "
              "gold in the summer of 1971, the secret weekend at Camp David, the speech itself in Nixon's own words, and "
              "what it has meant for the dollar in your pocket since. Every claim is sourced below.")
FOOTAGE_NOTE = ("Footage and photos: US government works and public-domain films (Internet Archive), Wikimedia Commons "
                "and Pexels/Pixabay. Credits:")
DISCLOSURE = ("Narration: the narrator's voice is AI-generated (synthetic speech). The soundbites of President Nixon and "
              "President Reagan are their real recorded voices.\n")
HASHTAGS = "#GoldStandard #Nixon #MoneyHistory #Inflation #USDollar"

SOURCES = [
    "Nixon's address, Aug 15 1971 (American Presidency Project): https://www.presidency.ucsb.edu/documents/address-the-nation-outlining-new-economic-policy-the-challenge-peace",
    "Federal Reserve History, gold convertibility ends: https://www.federalreservehistory.org/essays/gold_convertibility_ends",
    "US State Dept historian, Nixon and the end of Bretton Woods: https://history.state.gov/milestones/1969-1976/nixon-shock",
    "PBS Commanding Heights, Nixon and gold: https://www.pbs.org/wgbh/commandingheights/shared/minitext/ess_nixongold.html",
    "Wikipedia, Nixon shock: https://en.wikipedia.org/wiki/Nixon_shock",
    "Wikipedia, Triffin dilemma: https://en.wikipedia.org/wiki/Triffin_dilemma",
    "Wikipedia, Exorbitant privilege: https://en.wikipedia.org/wiki/Exorbitant_privilege",
    "New York Fed Monthly Review, Sept 1971 (Dow +32.93): https://www.newyorkfed.org/medialibrary/media/research/monthly_review/1971_pdf/09_2_71.pdf",
    "Nixon Library, Aug 15 1971 almanac and phone log: https://www.nixonlibrary.gov/research/almanac/august-15-1971",
    "Chatham House, Sept 2021 (Connally, Smithsonian): https://www.chathamhouse.org/2021/09/policymakers-can-learn-nixons-dollar-shock",
    "Ford Library, gold order, Dec 31 1974: https://www.fordlibrarymuseum.gov/sites/default/files/pdf_documents/library/document/0248/whpr19741231-019.pdf",
    "Cleveland Fed, The Surge in Gold Prices, Jan 28 1980 ($835)",
    "BLS historical CPI-U (Aug 1971 = 40.8; 1971-81 inflation): https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202101.pdf",
    "BLS CPI release, Dec 10 2026 (Nov 2026 = 336.040, +3.7%): https://www.bls.gov/news.release/archives/cpi_12102026.htm",
    "FRED, total public debt, Q3 1971 ($412 billion): https://fred.stlouisfed.org/series/GFDEBTN",
    "AP via OPB, US debt tops $40 trillion, Aug 19 2026",
    "IMF data brief, Sept 30 2026 (dollar 56.7% of reserves): https://data.imf.org/en/news/imf-data-brief-september-30",
    "TIME, Controls: A Threat of Food Shortage, Jul 9 1973: https://time.com/archive/6841371/controls-a-threat-of-food-shortage/",
    "Burton Abrams, How Richard Nixon Pressured Arthur Burns, JEP 2006: https://fraser.stlouisfed.org/files/docs/meltzer/jep_2006_abrams_how_richard_nixon.pdf",
    "Wikipedia, 1973-74 stock market crash: https://en.wikipedia.org/wiki/1973%E2%80%9374_stock_market_crash",
    "Gold closes 9 Dec 2026 ($3,833) and 29 Jan 2026 ($5,478): MeltValue",
]
