const width = 1200;
const height = 650;

const svg = d3.select("#map")
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .attr("viewBox", `0 0 ${width} ${height}`);

const projection = d3.geoNaturalEarth1()
    .scale(200)
    .translate([width / 2, height / 2]);

const path = d3.geoPath()
    .projection(projection);

// Separate drawing layers
let clubTransferCounts = new Map();

const radiusScale = d3.scaleSqrt()
    .domain([0, 1])
    .range([3, 15])
    .clamp(true);

const zoomLayer = svg.append("g");

const mapLayer = zoomLayer.append("g");
const transferLayer = zoomLayer.append("g");
const hitLayer = zoomLayer.append("g");
const clubLayer = zoomLayer.append("g");

// Zooming and panning
const zoom = d3.zoom()
    .scaleExtent([1, 30])
    .on("zoom", function(event) {
        zoomLayer.attr("transform", event.transform);

        const k = event.transform.k;

        clubLayer.selectAll("circle")
            .attr("r", d =>
                radiusScale(
                    clubTransferCounts.get(d.club_id) || 0
                ) / k
            )
            .attr("stroke-width", 1 / k);

        transferLayer.selectAll("path")
            .attr("stroke-width", 1.5 / k);

        hitLayer.selectAll("path")
            .attr("stroke-width", 18 / k);

        mapLayer.selectAll("path")
            .attr("stroke-width", 0.5 / k);
    });

svg.call(zoom);

// Load all datasets
Promise.all([
    d3.json("https://raw.githubusercontent.com/holtzy/D3-graph-gallery/master/DATA/world.geojson"),
    d3.csv("clubs_geo.csv", d3.autoType),
    d3.csv("transfers_clean.csv", d3.autoType)

]).then(function([world, clubs, transfers]) {

    // Draw the world map
    mapLayer.selectAll("path")
        .data(world.features)
        .join("path")
        .attr("d", path)
        .attr("fill", "#e0e0e0")
        .attr("stroke", "white")
        .attr("stroke-width", 0.5);

    // Create a club lookup
    const clubLookup = new Map(
        clubs.map(d => [d.club_id, d])
    );

    // Keep transfers with known club coordinates
    const validTransfers = transfers.filter(d =>
        clubLookup.has(d.from_id) &&
        clubLookup.has(d.to_id) &&
        d.from_id !== d.to_id
    );

    console.log("Mapped transfers:", validTransfers.length);

    // Select all dropdown elements
    const leagueFilter = d3.select("#leagueFilter");
    const clubFilter = d3.select("#clubFilter");
    const yearFilter = d3.select("#yearFilter");
    const typeFilter = d3.select("#typeFilter");
    const directionFilter = d3.select("#directionFilter");

    // Populate clubs based on selected league
    function updateClubDropdown() {
        const selectedLeague = leagueFilter.property("value");

        const leagueClubs = clubs.filter(d =>
            d.league &&
            d.league !== "Other" &&
            (selectedLeague === "all" ||
                d.league === selectedLeague)
        );

        leagueClubs.sort((a, b) =>
            a.club_name.localeCompare(b.club_name)
        );

        clubFilter.selectAll("option.club-option")
            .data(leagueClubs, d => d.club_id)
            .join("option")
            .attr("class", "club-option")
            .attr("value", d => d.club_id)
            .text(d => d.club_name)
            .order();

        clubFilter.property("value", "all");
    }

    updateClubDropdown();

    // Populate year dropdown
    const years = [...new Set(validTransfers.map(d => d.year))]
        .filter(year => year != null)
        .sort((a, b) => b - a);

    yearFilter.selectAll("option.year-option")
        .data(years)
        .join("option")
        .attr("class", "year-option")
        .attr("value", d => d)
        .text(d => d);

    // Populate transfer type dropdown
    const types = [...new Set(validTransfers.map(d => d.type))]
        .filter(type => type != null)
        .sort();

    typeFilter.selectAll("option.type-option")
        .data(types)
        .join("option")
        .attr("class", "type-option")
        .attr("value", d => d)
        .text(d => d);

    // Transfer colors
    const transferColors = d3.scaleOrdinal()
        .domain(["Fee", "Loan", "Free", "Loan return", "Unknown"])
        .range(["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#999999"])
        .unknown("#999999");

    // Define directional arrowheads
    const defs = svg.append("defs");

    transferColors.domain().forEach((type, i) => {
        defs.append("marker")
            .attr("id", `arrow-${i}`)
            .attr("viewBox", "0 -5 10 10")
            .attr("refX", 16)
            .attr("refY", 0)
            .attr("markerWidth", 7)
            .attr("markerHeight", 7)
            .attr("orient", "auto")
            .append("path")
            .attr("d", "M0,-5 L10,0 L0,5 Z")
            .attr("fill", transferColors(type));
    });

    // Draw curved transfer connections
    transferLayer.selectAll("path")
        .data(validTransfers)
        .join("path")
        .attr("d", function(d) {
            const source = clubLookup.get(d.from_id);
            const target = clubLookup.get(d.to_id);

            const [x1, y1] = projection([
                source.longitude, source.latitude
            ]);

            const [x2, y2] = projection([
                target.longitude, target.latitude
            ]);

            const mx = (x1 + x2) / 2 - (y2 - y1) * 0.3;
            const my = (y1 + y2) / 2 + (x2 - x1) * 0.3;

            return `M${x1},${y1} Q${mx},${my} ${x2},${y2}`;
        })
        .attr("fill", "none")
        .attr("stroke", d => transferColors(d.type))
        .attr("stroke-width", 1)
        .attr("opacity", 0.65)
        .append("title")
        .text(d => `
Player: ${d.player_name}
From: ${d.from_name}
To: ${d.to_name}
Year: ${d.year}
Transfer Type: ${d.type}
Fee: ${d.fee_eur != null
            ? "€" + d.fee_eur.toLocaleString()
            : "Not disclosed"}
        `);

    // Create invisible clickable transfer connections
    const visualPaths = transferLayer.selectAll("path").nodes();

    hitLayer.selectAll("path")
        .data(validTransfers)
        .join("path")
        .attr("d", (d, i) =>
            visualPaths[i].getAttribute("d")
        )
        .attr("fill", "none")
        .attr("stroke", "transparent")
        .attr("stroke-width", 18)
        .style("pointer-events", "stroke")
        .style("cursor", "pointer")
        .on("click", function(event, d) {
            event.stopPropagation();
            showPlayerDetails(d);
        })
        .append("title")
        .text((d, i) =>
            visualPaths[i].querySelector("title").textContent
        );

    // Display selected player information
    function showPlayerDetails(d) {
        const playerDetails = d3.select("#playerDetails");

        playerDetails.html("");

        playerDetails.append("h3")
            .text(d.player_name);

        const details = [
            ["From", d.from_name],
            ["To", d.to_name],
            ["Year", d.year],
            ["Transfer Type", d.type],
            ["Transfer Fee", d.fee_eur != null
                ? "€" + d.fee_eur.toLocaleString()
                : "Not disclosed"]
        ];

        details.forEach(([label, value]) => {
            const row = playerDetails.append("p");

            row.append("strong")
                .text(label + ": ");

            row.append("span")
                .text(value);
        });

        // Retrieve available player transfer history
        const playerHistory = transfers.filter(
            t => t.player_id === d.player_id
        ).sort((a, b) => b.year - a.year);

        // Expandable full transfer statistics
        const fullStats = playerDetails.append("details");

        fullStats.append("summary")
            .text("Full Stats — Transfer History");

        fullStats.append("p")
            .text("Recorded Transfers: " + playerHistory.length);

        fullStats.append("p")
            .text("Total Disclosed Fees: €" +
                d3.sum(playerHistory, t => t.fee_eur)
                    .toLocaleString()
            );

        playerHistory.forEach(t => {
            fullStats.append("p")
                .text(`${t.year}: ${t.from_name} → ${t.to_name}`);
        });
    }

    // Draw soccer club markers
    clubLayer.selectAll("circle")
        .data(clubs)
        .join("circle")
        .attr("cx", d => projection([d.longitude, d.latitude])[0])
        .attr("cy", d => projection([d.longitude, d.latitude])[1])
        .attr("r", 4)
        .attr("fill", "#0072B2")
        .attr("stroke", "white")
        .attr("stroke-width", 1)
        .style("cursor", d =>
            d.league !== "Other" ? "pointer" : "default"
        )
        .on("click", function(event, d) {
            if (d.league === "Other") {
                return;
            }

            leagueFilter.property("value", d.league);
            updateClubDropdown();
            clubFilter.property("value", String(d.club_id));
            updateFilters();
        })
        .append("title")
        .text(d => `${d.club_name} — ${d.league}`);

    // Apply all five filters together
    function updateFilters() {
        const selectedLeague = leagueFilter.property("value");
        const selectedClub = clubFilter.property("value");
        const selectedYear = yearFilter.property("value");
        const selectedType = typeFilter.property("value");

        // Disable direction when all clubs are selected
        directionFilter.property(
            "disabled", selectedClub === "all"
        );

        if (selectedClub === "all") {
            directionFilter.property("value", "all");
        }

        const selectedDirection =
            directionFilter.property("value");

        // Filter transfer records
        const filteredTransfers = validTransfers.filter(d => {
            const sourceLeague = clubLookup.get(d.from_id).league;
            const targetLeague = clubLookup.get(d.to_id).league;

            const leagueMatch =
                selectedLeague === "all"
                    ? (
                        (sourceLeague && sourceLeague !== "Other") ||
                        (targetLeague && targetLeague !== "Other")
                    )
                    : (
                        sourceLeague === selectedLeague ||
                        targetLeague === selectedLeague
                    );

            const clubMatch =
                selectedClub === "all" ||
                d.from_id === Number(selectedClub) ||
                d.to_id === Number(selectedClub);

            const yearMatch =
                selectedYear === "all" ||
                d.year === Number(selectedYear);

            const typeMatch =
                selectedType === "all" ||
                d.type === selectedType;

            const directionMatch =
                selectedClub === "all" ||
                selectedDirection === "all" ||
                (selectedDirection === "incoming" &&
                    d.to_id === Number(selectedClub)) ||
                (selectedDirection === "outgoing" &&
                    d.from_id === Number(selectedClub));

            return leagueMatch &&
                clubMatch &&
                yearMatch &&
                typeMatch &&
                directionMatch;
        });

        // Count transfers involving each club
        clubTransferCounts = new Map();

        filteredTransfers.forEach(d => {
            clubTransferCounts.set(
                d.from_id,
                (clubTransferCounts.get(d.from_id) || 0) + 1
            );

            clubTransferCounts.set(
                d.to_id,
                (clubTransferCounts.get(d.to_id) || 0) + 1
            );
        });

        radiusScale.domain([
            0,
            d3.max([...clubTransferCounts.values()]) || 1
        ]);

        const currentZoom = d3.zoomTransform(svg.node()).k;

        clubLayer.selectAll("circle")
            .attr("r", d =>
                radiusScale(
                    clubTransferCounts.get(d.club_id) || 0
                ) / currentZoom
            );

        const visibleTransfers = new Set(filteredTransfers);

        hitLayer.selectAll("path")
            .style("display", d =>
                visibleTransfers.has(d) ? null : "none"
            );

        const connectedClubs = new Set(
            filteredTransfers.flatMap(d => [
                d.from_id, d.to_id
            ])
        );

        // Show matching transfer connections
        transferLayer.selectAll("path")
            .style("display", d =>
                visibleTransfers.has(d) ? null : "none"
            )
            .attr("opacity", selectedClub == "all" ? 0.08 : 0.65)
            .attr("marker-end", d => {
                if (selectedClub === "all") {
                    return null;
                }

                const index = transferColors.domain().indexOf(d.type);

                return `url(#arrow-${index === -1 ? 4 : index})`;
            });

        // Highlight selected and connected clubs
        clubLayer.selectAll("circle")
            .style("opacity", d =>
                d.club_id === Number(selectedClub) ||
                connectedClubs.has(d.club_id)
                    ? 1 : 0.15
            )
            .attr("fill", d =>
                d.club_id === Number(selectedClub)
                    ? "#D55E00"
                    : "#0072B2"
            );

        // Calculate summary statistics
        const totalTransfers = filteredTransfers.length;

        const paidTransfers = filteredTransfers.filter(
            d => d.type === "Fee"
        ).length;

        const loanTransfers = filteredTransfers.filter(
            d => d.type === "Loan"
        ).length;

        const totalFees = d3.sum(
            filteredTransfers,
            d => d.fee_eur
        );

        // Update summary cards
        d3.select("#totalTransfers")
            .text(totalTransfers.toLocaleString());

        d3.select("#paidTransfers")
            .text(paidTransfers.toLocaleString());

        d3.select("#loanTransfers")
            .text(loanTransfers.toLocaleString());

        d3.select("#totalFees")
            .text("€" + totalFees.toLocaleString());

        // Identify the selected club or league
        const selectedClubIds = new Set(
            clubs.filter(d => {
                if (selectedClub !== "all") {
                    return d.club_id === Number(selectedClub);
                }

                return d.league !== "Other" &&
                    (selectedLeague === "all" ||
                        d.league === selectedLeague);
            }).map(d => d.club_id)
        );

        // Incoming transfers
        const incomingTransfers = filteredTransfers.filter(d =>
            selectedClubIds.has(d.to_id) &&
            !selectedClubIds.has(d.from_id)
        );

        // Outgoing transfers
        const outgoingTransfers = filteredTransfers.filter(d =>
            selectedClubIds.has(d.from_id) &&
            !selectedClubIds.has(d.to_id)
        );

        // Calculate financial statistics
        const totalSpent = d3.sum(
            incomingTransfers, d => d.fee_eur
        );

        const totalReceived = d3.sum(
            outgoingTransfers, d => d.fee_eur
        );

        const netSpend = totalSpent - totalReceived;

        const netFlow =
            incomingTransfers.length - outgoingTransfers.length;

        // Update statistics
        d3.select("#incomingTransfers")
            .text(incomingTransfers.length.toLocaleString());

        d3.select("#outgoingTransfers")
            .text(outgoingTransfers.length.toLocaleString());

        d3.select("#netFlow")
            .text((netFlow > 0 ? "+" : "") + netFlow);

        d3.select("#netSpend")
            .text(
                (netSpend < 0 ? "-€" : "€") +
                Math.abs(netSpend).toLocaleString()
            );

        // Update transfer count
        d3.select("#transferCount")
            .text(`Showing ${filteredTransfers.length.toLocaleString()} mapped transfers`);
    }

    // Listen for changes to league selection
    leagueFilter.on("change", function() {
        updateClubDropdown();
        updateFilters();
    });

    // Listen for changes to remaining filters
    clubFilter.on("change", updateFilters);
    yearFilter.on("change", updateFilters);
    typeFilter.on("change", updateFilters);
    directionFilter.on("change", updateFilters);

    // Automatically zoom into Europe
    const [europeX, europeY] = projection([5, 47]);

    // Europe view preset
    d3.select("#europeView").on("click", function() {
        svg.transition()
            .duration(750)
            .call(
                zoom.transform,
                d3.zoomIdentity
                    .translate(width / 2, height / 2)
                    .scale(7)
                    .translate(-europeX, -europeY)
            );
    });

    // Global view preset
    d3.select("#globalView").on("click", function() {
        svg.transition()
            .duration(750)
            .call(
                zoom.transform,
                d3.zoomIdentity
            );
    });

    // Reset filters
    d3.select("#resetFilters").on("click", function() {
        leagueFilter.property("value", "all");

        updateClubDropdown();

        clubFilter.property("value", "all");
        yearFilter.property("value", "all");
        typeFilter.property("value", "all");
        directionFilter.property("value", "all");

        updateFilters();

        svg.transition()
            .duration(500)
            .call(
                zoom.transform,
                d3.zoomIdentity
                    .translate(width / 2, height / 2)
                    .scale(7)
                    .translate(-europeX, -europeY)
            );
    });

    // Zoom in
    d3.select("#zoomIn").on("click", function() {
        svg.transition()
            .duration(300)
            .call(zoom.scaleBy, 1.5);
    });

    // Zoom out
    d3.select("#zoomOut").on("click", function() {
        svg.transition()
            .duration(300)
            .call(zoom.scaleBy, 1 / 1.5);
    });

    svg.call(
        zoom.transform,
        d3.zoomIdentity
            .translate(width / 2, height / 2)
            .scale(7)
            .translate(-europeX, -europeY)
    );

    
    leagueFilter.property("value", "Premier League");

    updateClubDropdown();

    clubFilter.property("value", "49");

    
    updateFilters();

}).catch(function(error) {
    console.error("Error loading data:", error);

    d3.select("#transferCount")
        .text("Error loading map data. Check the browser console.");
});