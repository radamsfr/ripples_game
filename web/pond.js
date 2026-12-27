class PondRenderer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext("2d");

        this.pondSize = 10;
        this.scale = canvas.width / this.pondSize;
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

    render(snapshot) {
        this.drawBackground();

        // Bubbles
        for (const bubble of snapshot.bubble_positions) {
            this.drawCircle(bubble, 0.065, "lightcyan", false);
        }

        // Estimated fish
        if (snapshot.estimated_position !== null) {
            this.drawCircle(
                snapshot.estimated_position,
                0.14,
                "rgba(255, 165, 0, 0.35)"
            );
        }

        // True fish
        this.drawCircle(snapshot.fish_position, 0.14, "orange");

        // Ducks
        this.drawCircle(snapshot.duck_position, 0.16, "gold");
        this.drawCircle(snapshot.baseline_duck_position, 0.16, "#c5a3d8");

        // Target position
        this.drawTarget(snapshot.target_position);
    }
}