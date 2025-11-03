import { Component, signal, Input } from '@angular/core';

interface Suggestion {
  category: string;
  tips: string[];
  count?: number;
}

@Component({
  selector: 'app-suggestion-panel',
  imports: [],
  templateUrl: './suggestion-panel.html',
  styleUrl: './suggestion-panel.css',
})
export class SuggestionPanel {
  @Input() suggestions: Suggestion[] = [];

  expandedCategory = signal<string | null>(null);

  toggleCategory(category: string) {
    if (this.expandedCategory() === category) {
      this.expandedCategory.set(null);
    } else {
      this.expandedCategory.set(category);
    }
  }

  isExpanded(category: string): boolean {
    return this.expandedCategory() === category;
  }
}
