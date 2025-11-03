import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ResumeReport } from './resume-report';

describe('ResumeReport', () => {
  let component: ResumeReport;
  let fixture: ComponentFixture<ResumeReport>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ResumeReport]
    })
    .compileComponents();

    fixture = TestBed.createComponent(ResumeReport);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
