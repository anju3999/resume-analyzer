import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { ResumeReportAIComponent } from './resume-report-ai';

describe('ResumeReportAIComponent', () => {
  let component: ResumeReportAIComponent;
  let fixture: ComponentFixture<ResumeReportAIComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ResumeReportAIComponent, RouterTestingModule],
    }).compileComponents();

    fixture = TestBed.createComponent(ResumeReportAIComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
