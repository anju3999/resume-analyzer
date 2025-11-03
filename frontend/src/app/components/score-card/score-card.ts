import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-score-card',
  imports: [],
  templateUrl: './score-card.html',
  styleUrl: './score-card.css',
})
export class ScoreCard {
  @Input() score: number = 0;
  maxScore: number = 100;

  get progressPercentage(): number {
    return (this.score / this.maxScore) * 100;
  }

  get progressOffset(): number {
    const circumference = 2 * Math.PI * 85; // radius = 85
    const percentage = this.score / this.maxScore;
    return circumference * (1 - percentage);
  }
}

