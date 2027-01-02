class PondRenderer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext("2d");

        this.pondSize = 10;
        this.scale = canvas.width / this.pondSize;

        // Bubble ripple configuration
        this.rippleDuration = 0.55;
        this.rippleInitialRadius = 0.065;
        this.rippleFinalRadius = 0.45;

        // Load color palette from CSS
        const styles = getComputedStyle(document.documentElement);

        const getColor = (name) =>
            styles.getPropertyValue(`--color-${name}`).trim();

        this.colors = {
            pond: getColor("pond"),
            fish: getColor("fish"),
            kalmanDuck: getColor("kalman-duck"),
            baselineDuck: getColor("baseline-duck"),
            target: getColor("target"),
            bubble: getColor("bubble"),
            phantomFish: getColor("phantom-fish"),
            phantomOutline: getColor("phantom-outline"),
            uncertaintyFill: getColor("uncertainty-fill"),
            uncertaintyOutline: getColor("uncertainty-outline"),
            pondDot: getColor("pond-dot"),
            lilyPad: getColor("lily-pad"),
            lilyPadOutline: getColor("lily-pad-outline"),
            rock: getColor("rock"),
            rockOutline: getColor("rock-outline"),
        };

        // Background texture
        this.dotPattern = this.createDotPattern();

        // Decorative lily pads
        this.lilyPadScale = 1.35;
        this.lilyPads = this.initializeLilyPads();

        // Decorative rocks
        this.rockScale = 1.0;
        this.rocks = this.initializeRocks();

        // Visibility states
        this.fishIsVisible = true;
        this.comparisonIsVisible = false;
        this.minimalMode = false;
    }

    worldToCanvas(position) {
        return [
            position[0] * this.scale,
            this.canvas.height - position[1] * this.scale
        ];
    }

    canvasToWorld(position) {
        return [
            position[0] / this.scale,
            (this.canvas.height - position[1]) / this.scale
        ];
    }

    createDotPattern() {
        const spacing = Math.max(1, Math.round(0.33 * this.scale));
        const radius = 0.014 * this.scale;

        // Create a small repeating tile
        const tile = document.createElement("canvas");

        tile.width = spacing;
        tile.height = spacing;

        const ctx = tile.getContext("2d");

        // Draw a single dot
        ctx.beginPath();

        ctx.arc(
            spacing / 2,
            spacing / 2,
            radius,
            0,
            2 * Math.PI
        );

        ctx.fillStyle = this.colors.pondDot;
        ctx.fill();

        return this.ctx.createPattern(tile, "repeat");
    }

    initializeLilyPads() {
        const lilyPads = [
            { position: [0.55, 9.20], radius: 0.55 },
            { position: [1.35, 9.55], radius: 0.36 },
            { position: [0.33, 8.25], radius: 0.31 },

            { position: [9.20, 8.85], radius: 0.47 },
            { position: [9.55, 8.10], radius: 0.30 },

            { position: [0.75, 0.85], radius: 0.47 },

            { position: [8.65, 0.55], radius: 0.53 },
            { position: [9.55, 1.20], radius: 0.39 },
            { position: [7.80, 0.28], radius: 0.36 }
        ];

        // Randomize lily pad orientations
        for (const lilyPad of lilyPads) {
            lilyPad.rotation = Math.random() * 2 * Math.PI;
        }

        return lilyPads;
    }

    initializeRocks() {
        const rocks = [
            { position: [0.08, 6.30], radiusX: 0.42, radiusY: 0.28 },
            { position: [0.42, 5.92], radiusX: 0.25, radiusY: 0.17 },

            { position: [4.83, 9.92], radiusX: 0.50, radiusY: 0.28 },
            { position: [5.47, 9.78], radiusX: 0.25, radiusY: 0.17 },

            { position: [9.78, 3.80], radiusX: 0.44, radiusY: 0.28 },
            { position: [9.50, 3.28], radiusX: 0.25, radiusY: 0.17 },

            { position: [3.00, 0.14], radiusX: 0.47, radiusY: 0.31 },
            { position: [3.61, 0.08], radiusX: 0.25, radiusY: 0.17 }
        ];

        // Randomize rock orientations
        for (const rock of rocks) {
            rock.rotation = Math.random() * 2 * Math.PI;
        }

        return rocks;
    }

    drawBackground() {
        // Pond color
        this.ctx.fillStyle = this.colors.pond;

        this.ctx.fillRect(
            0,
            0,
            this.canvas.width,
            this.canvas.height
        );

        // Dotted texture
        this.ctx.fillStyle = this.dotPattern;

        this.ctx.fillRect(
            0,
            0,
            this.canvas.width,
            this.canvas.height
        );
    }

    drawCircle(position, radius, color, filled = true) {
        const [x, y] = this.worldToCanvas(position);

        this.ctx.beginPath();

        this.ctx.arc(
            x,
            y,
            radius * this.scale,
            0,
            2 * Math.PI
        );

        if (filled) {
            this.ctx.fillStyle = color;
            this.ctx.fill();
        } else {
            this.ctx.strokeStyle = color;
            this.ctx.lineWidth = 1;
            this.ctx.stroke();
        }
    }

    drawLilyPads() {
        const sinusAngle = Math.PI / 4;

        for (const { position, radius, rotation } of this.lilyPads) {
            const [x, y] = this.worldToCanvas(position);

            const scaledRadius =
                radius * this.lilyPadScale * this.scale;

            this.ctx.save();

            this.ctx.translate(x, y);
            this.ctx.rotate(rotation);

            this.ctx.beginPath();
            this.ctx.moveTo(0, 0);

            this.ctx.arc(
                0,
                0,
                scaledRadius,
                sinusAngle / 2,
                2 * Math.PI - sinusAngle / 2
            );

            this.ctx.closePath();

            this.ctx.fillStyle = this.colors.lilyPad;
            this.ctx.fill();

            this.ctx.strokeStyle = this.colors.lilyPadOutline;
            this.ctx.lineWidth = 1;
            this.ctx.stroke();

            this.ctx.restore();
        }
    }

    drawRocks() {
        for (const { position, radiusX, radiusY, rotation } of this.rocks) {
            const [x, y] = this.worldToCanvas(position);

            this.ctx.save();

            this.ctx.beginPath();

            this.ctx.ellipse(
                x,
                y,
                radiusX * this.rockScale * this.scale,
                radiusY * this.rockScale * this.scale,
                rotation,
                0,
                2 * Math.PI
            );

            this.ctx.fillStyle = this.colors.rock;
            this.ctx.fill();

            this.ctx.strokeStyle = this.colors.rockOutline;
            this.ctx.lineWidth = 1;
            this.ctx.stroke();

            this.ctx.restore();
        }
    }

    drawBubbleRipple(position, age) {
        const duration = this.rippleDuration;

        if (age < 0 || age >= duration) {
            return;
        }

        const progress = age / duration;

        const initialRadius = this.rippleInitialRadius;
        const finalRadius = this.rippleFinalRadius;

        const radius = initialRadius + (finalRadius - initialRadius) * progress;

        const opacity = 0.65 * (1 - progress);

        this.ctx.save();

        this.ctx.globalAlpha = opacity;

        this.drawCircle(position, radius, this.colors.bubble, false);

        this.ctx.restore();
    }

    drawTarget(position) {
        const [x, y] = this.worldToCanvas(position);

        const halfLength = 0.12 * this.scale;

        this.ctx.beginPath();

        this.ctx.moveTo(x - halfLength, y);
        this.ctx.lineTo(x + halfLength, y);

        this.ctx.moveTo(x, y - halfLength);
        this.ctx.lineTo(x, y + halfLength);

        this.ctx.strokeStyle = this.colors.target;
        this.ctx.lineWidth = 0.024 * this.scale;
        this.ctx.stroke();
    }

    drawPhantomFish(position) {
        const radius = 0.14;

        // Translucent interior
        this.drawCircle(position, radius, this.colors.phantomFish);

        // Dashed circumference
        this.ctx.save();

        this.ctx.setLineDash([3, 3]);

        this.drawCircle(position, radius, this.colors.phantomOutline, false);

        this.ctx.restore();
    }

    drawUncertaintyEllipse(position, ellipse) {
        const [x, y] = this.worldToCanvas(position);

        const radiusX = ellipse.width * this.scale / 2;
        const radiusY = ellipse.height * this.scale / 2;

        const angle = -ellipse.angle * Math.PI / 180;

        this.ctx.save();

        this.ctx.beginPath();

        this.ctx.ellipse(
            x,
            y,
            radiusX,
            radiusY,
            angle,
            0,
            2 * Math.PI
        );

        this.ctx.fillStyle = this.colors.uncertaintyFill;
        this.ctx.fill();

        this.ctx.strokeStyle = this.colors.uncertaintyOutline;
        this.ctx.lineWidth = 1.5;
        this.ctx.setLineDash([4, 4]);
        this.ctx.stroke();

        this.ctx.restore();
    }

    render(snapshot) {
        // Render in reverse Z order
        this.drawBackground();

        // Target position
        if (this.fishIsVisible) {
            this.drawTarget(snapshot.target_position);
        }
        
        // True fish
        if (this.fishIsVisible) {
            this.drawCircle(snapshot.fish_position, 0.14, this.colors.fish);
        }
        
        // Uncertainty ellipse
        if (
            snapshot.estimated_position !== null &&
            snapshot.uncertainty_ellipse !== null
        ) {
            this.drawUncertaintyEllipse(
                snapshot.estimated_position,
                snapshot.uncertainty_ellipse
            );
        }

        // Estimated fish
        if (snapshot.estimated_position !== null) {
            this.drawPhantomFish(snapshot.estimated_position);
        }
        
        // Bubbles
        for (const bubble of snapshot.bubble_positions) {
            this.drawCircle(bubble, 0.065, this.colors.bubble, false);
        }

        // Bubble ripples
        if (!this.minimalMode) {
            snapshot.bubble_positions.forEach((position, index) => {
                const age =
                    snapshot.simulation_time -
                    snapshot.bubble_timestamps[index];

                this.drawBubbleRipple(position, age);
            });
        }

        // Decorative pond elements
        if (!this.minimalMode) {
            this.drawRocks();
            this.drawLilyPads();
        }

        // Baseline duck
        if (this.comparisonIsVisible) {
            this.drawCircle(snapshot.baseline_duck_position, 0.16, this.colors.baselineDuck);
        }

        // Kalman duck
        this.drawCircle(snapshot.duck_position, 0.16, this.colors.kalmanDuck);

    }
}