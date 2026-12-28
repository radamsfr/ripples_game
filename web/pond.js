class PondRenderer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext("2d");

        this.pondSize = 10;
        this.scale = canvas.width / this.pondSize;

        // Visibility states
        this.fishIsVisible = true;
        this.comparisonIsVisible = false;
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

    drawBackground() {
        this.ctx.fillStyle = "#428b85";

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

    drawTarget(position) {
        const [x, y] = this.worldToCanvas(position);

        const halfLength = 0.12 * this.scale;

        this.ctx.beginPath();

        this.ctx.moveTo(x - halfLength, y);
        this.ctx.lineTo(x + halfLength, y);

        this.ctx.moveTo(x, y - halfLength);
        this.ctx.lineTo(x, y + halfLength);

        this.ctx.strokeStyle = "white";
        this.ctx.lineWidth = 0.024 * this.scale;
        this.ctx.stroke();
    }

    drawPhantomFish(position) {
        const radius = 0.14;

        // Translucent interior
        this.drawCircle(
            position,
            radius,
            "rgba(255, 165, 0, 0.35)"
        );

        // Dashed circumference
        this.ctx.save();

        this.ctx.setLineDash([3, 3]);

        this.drawCircle(
            position,
            radius,
            "rgba(255, 220, 170, 0.9)",
            false
        );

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

        this.ctx.fillStyle = "rgba(224, 255, 255, 0.2)";
        this.ctx.fill();

        this.ctx.strokeStyle = "rgba(255, 255, 255, 0.5)";
        this.ctx.lineWidth = 1.5;
        this.ctx.setLineDash([4, 4]);
        this.ctx.stroke();

        this.ctx.restore();
    }

    render(snapshot) {
        this.drawBackground();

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

        // Bubbles
        for (const bubble of snapshot.bubble_positions) {
            this.drawCircle(bubble, 0.065, "lightcyan", false);
        }

        // Estimated fish
        if (snapshot.estimated_position !== null) {
            this.drawPhantomFish(snapshot.estimated_position);
        }

        // True fish
        if (this.fishIsVisible) {
            this.drawCircle(snapshot.fish_position, 0.14, "orange");
        }

        // Kalman duck
        this.drawCircle(snapshot.duck_position, 0.16, "gold");

        // Baseline duck
        if (this.comparisonIsVisible) {
            this.drawCircle(
                snapshot.baseline_duck_position,
                0.16,
                "#c5a3d8"
            );
        }

        // Target position
        if (this.fishIsVisible) {
            this.drawTarget(snapshot.target_position);
        }
    }
}